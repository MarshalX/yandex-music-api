import asyncio
import contextlib
import json
import logging
import os
import socket
import threading
import time
import traceback
from concurrent.futures import Future
from pathlib import Path
from typing import Awaitable, Callable, Dict, Iterator, List, Optional, Tuple, Union

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from typing_extensions import override
from websockets.asyncio.client import ClientConnection as AsyncClientConnection
from websockets.protocol import State
from websockets.sync.client import ClientConnection as SyncConnection
from websockets.sync.server import ServerConnection

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonConnectionClosedError,
    YnisonError,
    YnisonServerError,
    YnisonTimeoutError,
)
from yandex_music.ynison import (
    FrameRecorder,
    YnisonClient,
    YnisonClientAsync,
    YnisonPlayer,
    YnisonPlayerAsync,
    _base,
    _transport,
    messages,
)
from yandex_music.ynison._core.commands import StartCommand
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.models.ynison_redirect import RedirectResponse
from yandex_music.ynison.playback import (
    ConnectionState,
    DeviceProfile,
    PlayerHandler,
    Queue,
    QueueItem,
    Source,
    StartOptions,
)

from .ynison_drivers import (
    AsyncDriver,
    Driver,
    FakeProvider,
    FakeProviderAsync,
    SyncDriver,
    make_player_driver,
    make_remote_driver,
)
from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    FakeYnisonServer,
    SharedState,
    make_playing_status,
    make_queue,
    make_state,
    send_frames_then_close,
    send_frames_then_wait,
    wait_until,
)
from .ynison_session_harness import RecordingHandler

LONG_WAIT = 60.0
STALL_SECONDS = 3.0


class FailingHandler(RecordingHandler):
    """Плеер, у которого выбранный вызов один раз завершается исключением."""

    def __init__(self) -> None:
        super().__init__()
        self.failures: List[Tuple[str, BaseException]] = []

    def fail(self, name: str) -> None:
        for index, (failing_name, error) in enumerate(self.failures):
            if failing_name == name:
                del self.failures[index]
                raise error

    @override
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
        _ = super().load(item, position_ms, paused)
        self.fail('load')

        return None

    @override
    def pause(self) -> None:
        super().pause()
        self.fail('pause')

    def get_names(self) -> List[object]:
        return [call[0] for call in self.calls]


class CancelledHandler(FailingHandler):
    """Плеер, у которого загрузка ждёт задачу, отменённую самим приложением."""

    @override
    async def load(self, item: QueueItem, position_ms: int, paused: bool) -> None:
        is_first = len(self.calls) == 0
        _ = super().load(item, position_ms, paused)
        if not is_first:
            return

        inner = asyncio.ensure_future(asyncio.sleep(LONG_WAIT))
        await asyncio.sleep(0)
        _ = inner.cancel()
        await inner


class EndlessHandler(FailingHandler):
    """Плеер, у которого загрузка не заканчивается сама."""

    def __init__(self) -> None:
        super().__init__()
        self.is_load_cancelled = False

    @override
    async def load(self, item: QueueItem, position_ms: int, paused: bool) -> None:
        _ = super().load(item, position_ms, paused)
        try:
            await asyncio.sleep(LONG_WAIT)
        except asyncio.CancelledError:
            self.is_load_cancelled = True
            raise


class StubbornHandler(EndlessHandler):
    """Плеер, у которого загрузку нельзя отменить."""

    def __init__(self) -> None:
        super().__init__()
        self.is_stubborn = True

    @override
    async def load(self, item: QueueItem, position_ms: int, paused: bool) -> None:
        try:
            await super().load(item, position_ms, paused)
        except asyncio.CancelledError:
            if not self.is_stubborn:
                raise
            await asyncio.sleep(LONG_WAIT)


@pytest.fixture(autouse=True)
def fast_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    def uniform(_a: float, _b: float) -> float:
        return 0

    monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 10])
    monkeypatch.setattr(_base.random, 'uniform', uniform)


@pytest.fixture
def shared() -> SharedState:
    result = SharedState(make_state(status=make_playing_status(progress_ms=1000, paused=False)))
    result.get_device(PLAYER_DEVICE_ID).capabilities.can_be_player = True
    return result


@pytest.fixture
def server(shared: SharedState) -> Iterator[FakeYnisonServer]:
    fake = FakeYnisonServer()
    fake.default_state_script = shared.script
    yield fake
    fake.close()


@pytest.fixture(params=['sync', 'async'])
def kind(request: pytest.FixtureRequest) -> str:
    return str(request.param)


@pytest.fixture
def handler() -> FailingHandler:
    return FailingHandler()


@pytest.fixture
def player(kind: str, server: FakeYnisonServer, handler: FailingHandler) -> Iterator[Driver]:
    driver = make_player_driver(kind, server, handler)
    start(driver)
    yield driver
    driver.close()


@pytest.fixture
def remote(kind: str, server: FakeYnisonServer) -> Iterator[Driver]:
    driver = make_remote_driver(kind, server)
    start(driver)
    yield driver
    driver.close()


def start(driver: Driver) -> None:
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE, LONG_WAIT)


def activate(driver: Driver, handler: FailingHandler) -> None:
    driver.call('activate')
    wait_until(lambda: len(handler.calls) > 0, LONG_WAIT)
    wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE, LONG_WAIT)
    wait_until(lambda: driver.client._session._loading is None, LONG_WAIT)


def make_async_player(server: FakeYnisonServer, handler: PlayerHandler) -> YnisonPlayerAsync:
    profile = DeviceProfile('Test Player', app_name='fake-app')
    player = YnisonPlayerAsync('fake-token', handler, profile, device_id=CLIENT_DEVICE_ID)
    _ = server.patch_client(player)
    return player


async def wait_async(predicate: Callable[[], bool]) -> None:
    deadline = time.monotonic() + LONG_WAIT
    while not predicate():
        assert time.monotonic() < deadline
        await asyncio.sleep(0.005)


async def activate_async(player: YnisonPlayerAsync, handler: FailingHandler) -> None:
    await wait_async(lambda: player.connection_state is ConnectionState.PASSIVE)
    await player.activate()
    await wait_async(lambda: 'load' in handler.get_names())


def make_large_request() -> ynison_state.PutYnisonStateRequest:
    return messages.build_full_state_request(CLIENT_DEVICE_ID, title=os.urandom(200_000).hex())


def fill_send_buffer(driver: Driver) -> None:
    """Отправляет запросы, пока сокет не перестанет их принимать."""
    client = driver.client
    sent_at = [0.0]

    def flood() -> None:
        assert isinstance(client, YnisonClient)
        with contextlib.suppress(YnisonConnectionClosedError):
            while True:
                client.send(make_large_request())
                sent_at.append(time.monotonic())

    async def flood_async() -> None:
        assert isinstance(client, YnisonClientAsync)
        with contextlib.suppress(YnisonConnectionClosedError):
            while True:
                await client.send(make_large_request())
                sent_at.append(time.monotonic())

    if isinstance(driver, AsyncDriver):
        _ = asyncio.run_coroutine_threadsafe(flood_async(), driver._loop)
    else:
        threading.Thread(target=flood, daemon=True).start()
    wait_until(lambda: len(sent_at) > 1 and time.monotonic() - sent_at[-1] > STALL_SECONDS, LONG_WAIT)


def change_volume(driver: Driver) -> None:
    with contextlib.suppress(YnisonConnectionClosedError):
        driver.call('set_volume', 0.4, PLAYER_DEVICE_ID)


def is_closed(connection: Union[_transport.AsyncConnection, _transport.SyncConnection]) -> bool:
    if isinstance(connection, (AsyncClientConnection, SyncConnection)):
        return connection.protocol.state is State.CLOSED

    return connection.closed


def close_unnoticed(driver: Driver, server: FakeYnisonServer, shared: SharedState, gate: threading.Event) -> None:
    """Закрывает сокет, пока цикл приёма занят слушателем и не знает об обрыве."""
    entered = threading.Event()
    client = driver.client

    def block(_state: object) -> None:
        entered.set()
        _ = gate.wait(LONG_WAIT)

    async def block_async(_state: object) -> None:
        entered.set()
        _ = await asyncio.get_event_loop().run_in_executor(None, gate.wait, LONG_WAIT)

    _ = client.on_state(block_async) if isinstance(client, YnisonClientAsync) else client.on_state(block)
    shared.push(server)
    assert entered.wait(LONG_WAIT)

    connection = client._connection
    assert connection is not None
    server._state_connections[-1].close()
    wait_until(lambda: is_closed(connection), LONG_WAIT)


class TestDispatcher:
    def test_system_exit_does_not_stop_calls(self, server: FakeYnisonServer, handler: FailingHandler) -> None:
        driver = make_player_driver('sync', server, handler)
        errors: List[YnisonError] = []
        _ = driver.client.on_error(errors.append)
        handler.failures = [('load', SystemExit(1)), ('pause', SystemExit(2))]
        start(driver)

        driver.call('activate')
        wait_until(lambda: handler.get_names().count('load') == 2, LONG_WAIT)
        driver.call('pause')
        wait_until(lambda: len(errors) == 2, LONG_WAIT)
        driver.close()

        assert [type(error.__cause__) for error in errors] == [SystemExit, SystemExit]
        assert handler.get_names() == ['load', 'load', 'pause', 'stop']

    def test_cancelled_load_is_skipped(self, server: FakeYnisonServer) -> None:
        handler = CancelledHandler()
        driver = make_player_driver('async', server, handler)
        errors: List[YnisonError] = []
        _ = driver.client.on_error(errors.append)
        start(driver)

        driver.call('activate')
        wait_until(lambda: handler.get_names().count('load') == 2, LONG_WAIT)
        wait_until(lambda: driver.client._session._loading is None, LONG_WAIT)
        driver.close()

        assert len(errors) == 1

    def test_handler_failure_is_reported(self, player: Driver, handler: FailingHandler) -> None:
        errors: List[YnisonError] = []
        _ = player.client.on_error(errors.append)
        activate(player, handler)
        failure = ValueError('fake')
        handler.failures = [('pause', failure)]

        player.call('pause')
        wait_until(lambda: len(errors) == 1, LONG_WAIT)

        assert errors[0].__cause__ is failure

    def test_calls_work_after_abandoned_loop(
        self, server: FakeYnisonServer, shared: SharedState, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr('yandex_music.ynison.client_async._SESSION_CLEANUP_TIMEOUT', 0.1)
        handler = StubbornHandler()
        player = make_async_player(server, handler)

        async def play() -> None:
            async with player.session(LONG_WAIT):
                await activate_async(player, handler)

        loop = asyncio.new_event_loop()
        loop.run_until_complete(play())
        loop.close()
        names = handler.get_names()
        handler.calls.clear()
        shared.state.active_device_id_optional = None
        handler.is_stubborn = False
        monkeypatch.setattr('yandex_music.ynison.client_async._SESSION_CLEANUP_TIMEOUT', LONG_WAIT)
        asyncio.run(play())

        assert names == ['load']
        assert handler.get_names() == ['load', 'stop']


class TestStop:
    @pytest.mark.parametrize('is_loading', [False, True])
    def test_cancelled_connect(self, server: FakeYnisonServer, is_loading: bool) -> None:
        handler = EndlessHandler() if is_loading else FailingHandler()
        player = make_async_player(server, handler)

        async def run() -> None:
            task = asyncio.ensure_future(player.connect())
            await activate_async(player, handler)
            _ = task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task

        asyncio.run(run())

        assert handler.get_names() == ['load', 'stop']
        assert not player.is_active
        assert not isinstance(handler, EndlessHandler) or handler.is_load_cancelled

    @pytest.mark.parametrize('is_loading', [False, True])
    def test_loop_shutdown(self, server: FakeYnisonServer, is_loading: bool) -> None:
        handler = EndlessHandler() if is_loading else FailingHandler()
        player = make_async_player(server, handler)
        tasks: List[object] = []

        async def run() -> None:
            tasks.append(asyncio.ensure_future(player.connect()))
            await activate_async(player, handler)

        asyncio.run(run())

        assert handler.get_names() == ['load', 'stop']
        assert not player.is_active

    def test_session_cancels_load(self, server: FakeYnisonServer) -> None:
        handler = EndlessHandler()
        player = make_async_player(server, handler)
        errors: List[YnisonError] = []
        _ = player.on_error(errors.append)

        async def run() -> List[object]:
            async with player.session(LONG_WAIT):
                await activate_async(player, handler)
            return handler.get_names()

        assert asyncio.run(run()) == ['load', 'stop']
        assert handler.is_load_cancelled
        assert errors == []

    def test_keyboard_interrupt(self, server: FakeYnisonServer, shared: SharedState, handler: FailingHandler) -> None:
        driver = make_player_driver('sync', server, handler)
        player = driver.client
        assert isinstance(player, YnisonPlayer)
        failures: List[BaseException] = []

        def interrupt(_state: object) -> None:
            raise KeyboardInterrupt

        def run() -> None:
            try:
                player.connect()
            except KeyboardInterrupt as e:
                failures.append(e)
            player.disconnect()

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        wait_until(lambda: player.connection_state is ConnectionState.PASSIVE, LONG_WAIT)
        activate(driver, handler)
        _ = player.on_state(interrupt)
        shared.push(server)
        thread.join(LONG_WAIT)

        assert len(failures) == 1
        assert handler.get_names() == ['load', 'stop']
        assert not player.is_active


class TestConnectionLoss:
    @pytest.mark.parametrize(
        ('name', 'args'),
        [('release', ()), ('transfer_to', (PLAYER_DEVICE_ID,)), ('set_volume', (0.3, PLAYER_DEVICE_ID))],
    )
    def test_undelivered_command(
        self,
        player: Driver,
        handler: FailingHandler,
        server: FakeYnisonServer,
        shared: SharedState,
        name: str,
        args: Tuple[object, ...],
    ) -> None:
        activate(player, handler)
        gate = threading.Event()
        close_unnoticed(player, server, shared, gate)

        try:
            with pytest.raises(YnisonConnectionClosedError):
                player.call(name, *args)
        finally:
            gate.set()

    def test_release_offline(
        self, player: Driver, handler: FailingHandler, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        activate(player, handler)
        monkeypatch.setattr(player.client, '_READY_TIMEOUT', 0.05)
        gate = threading.Event()

        def stay_silent(_ws: ServerConnection, _server: FakeYnisonServer) -> None:
            _ = gate.wait(LONG_WAIT)

        server.default_state_script = stay_silent
        server._state_connections[-1].close()
        wait_until(lambda: player.client.connection_state is ConnectionState.CONNECTING, LONG_WAIT)

        try:
            with pytest.raises(YnisonConnectionClosedError):
                player.call('release')
        finally:
            gate.set()
        assert player.client._session.is_active

    def test_release_passive(self, player: Driver) -> None:
        player.call('release')

    def test_command_from_error_listener(
        self, remote: Driver, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(remote.client, '_READY_TIMEOUT', LONG_WAIT)
        failures: List[BaseException] = []

        async def seek_async(client: YnisonClientAsync) -> None:
            try:
                await client.seek(5)
            except YnisonError as e:
                failures.append(e)

        def seek(_error: YnisonError) -> Optional[Awaitable[None]]:
            if isinstance(remote.client, YnisonClientAsync):
                return seek_async(remote.client)
            try:
                remote.call('seek', 5)
            except YnisonError as e:
                failures.append(e)
            return None

        _ = remote.client.on_error(seek)
        server._state_connections[-1].close()
        wait_until(lambda: len(failures) > 0, LONG_WAIT / 4)

        assert isinstance(failures[0], YnisonConnectionClosedError)

    def test_connection_lost_before_edit(
        self, remote: Driver, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        client = remote.client
        wait_ready = client._wait_ready
        gate = threading.Event()

        def stay_silent(_ws: ServerConnection, _server: FakeYnisonServer) -> None:
            _ = gate.wait(LONG_WAIT)

        def lose() -> None:
            server.default_state_script = stay_silent
            server._state_connections[-1].close()

        def lose_after_check(*args: bool) -> Optional[Awaitable[None]]:
            if isinstance(remote, AsyncDriver):
                return lose_after_check_async(*args)
            _ = wait_ready(*args)
            lose()
            wait_until(lambda: not client._session.is_ready, LONG_WAIT)
            return None

        async def lose_after_check_async(*args: bool) -> None:
            result = wait_ready(*args)
            assert result is not None
            await result
            lose()
            await wait_async(lambda: not client._session.is_ready)

        monkeypatch.setattr(client, '_wait_ready', lose_after_check)
        before = client.playback_state.queue.items

        try:
            with pytest.raises(YnisonConnectionClosedError):
                remote.call('add_tracks', [QueueItem(id='2000')])
        finally:
            gate.set()
        assert client.playback_state.queue.items == before

    def test_disconnect_with_full_send_buffer(self, kind: str, server: FakeYnisonServer) -> None:
        gate = threading.Event()

        def stop_reading(ws: ServerConnection, fake: FakeYnisonServer) -> None:
            server.record(ws.recv())
            ws.send(fake.state_json)
            _ = gate.wait(LONG_WAIT)

        server.default_state_script = stop_reading
        driver = make_remote_driver(kind, server)
        start(driver)
        fill_send_buffer(driver)
        command = threading.Thread(target=change_volume, args=(driver,), daemon=True)
        command.start()
        time.sleep(STALL_SECONDS)

        try:
            stopper = threading.Thread(target=driver.close, daemon=True)
            stopper.start()
            stopper.join(LONG_WAIT / 4)
            assert not stopper.is_alive()
            assert not driver.client.is_running
            command.join(LONG_WAIT / 4)
            assert not command.is_alive()
        finally:
            gate.set()


class TestVolumeFromCallback:
    @staticmethod
    def make_callback(driver: Driver, done: threading.Event) -> Callable[[object], Optional[Awaitable[None]]]:
        client = driver.client

        def change(_value: object) -> None:
            assert isinstance(client, YnisonClient)
            client.set_volume(0.4, PLAYER_DEVICE_ID)
            done.set()

        async def change_async(_value: object) -> None:
            assert isinstance(client, YnisonClientAsync)
            await client.set_volume(0.4, PLAYER_DEVICE_ID)
            done.set()

        return change_async if isinstance(client, YnisonClientAsync) else change

    @pytest.mark.parametrize('name', ['on_state', 'on_playback', 'on_error'])
    def test_remote(self, remote: Driver, server: FakeYnisonServer, shared: SharedState, name: str) -> None:
        done = threading.Event()
        getattr(remote.client, name)(self.make_callback(remote, done))
        if name == 'on_error':
            server.push(json.dumps({'error': {'message': 'fake', 'http_code': 500}}))
        else:
            with shared.edit(server) as state:
                state.player_state.player_queue.current_playable_index = 1
                state.player_state.player_queue.version = messages.new_version(PLAYER_DEVICE_ID)

        assert done.wait(LONG_WAIT)
        _ = server.wait_received('updateVolumeInfo')

    def test_handler(self, player: Driver, handler: FailingHandler, monkeypatch: pytest.MonkeyPatch) -> None:
        done = threading.Event()
        callback = self.make_callback(player, done)

        def load(item: QueueItem, _position_ms: int, _paused: bool) -> Optional[Awaitable[None]]:
            return callback(item)

        monkeypatch.setattr(handler, 'load', load)
        player.call('activate')

        assert done.wait(LONG_WAIT)


class TestRestart:
    def test_connect_right_after_stop(
        self, server: FakeYnisonServer, handler: FailingHandler, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        driver = make_player_driver('sync', server, handler)
        client = driver.client
        assert isinstance(client, YnisonPlayer)
        start(driver)
        original = client._session_lock
        started = threading.Event()
        restarted: List[SyncDriver] = []

        class Lock:
            def __enter__(self) -> None:
                if not client.is_running and len(restarted) == 0:
                    restarted.append(SyncDriver(client))
                    start_session = client._session.start

                    def start_and_notify() -> SessionOutput:
                        started.set()
                        return start_session()

                    monkeypatch.setattr(client._session, 'start', start_and_notify)
                    restarted[0].start()
                    _ = started.wait(LONG_WAIT)
                _ = original.acquire()

            def __exit__(self, *_args: object) -> None:
                original.release()

        monkeypatch.setattr(client, '_session_lock', Lock())
        client.disconnect()
        assert driver.join() is None
        monkeypatch.setattr(client, '_session_lock', original)
        if len(restarted) == 0:
            restarted.append(SyncDriver(client))
            restarted[0].start()

        wait_until(lambda: client.latest_state is not None, LONG_WAIT)
        wait_until(lambda: client.connection_state is ConnectionState.PASSIVE)
        restarted[0].close()

    def test_connect_right_after_stop_async(
        self, server: FakeYnisonServer, handler: FailingHandler, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        player = make_async_player(server, handler)

        async def run() -> None:
            first = asyncio.ensure_future(player.connect())
            await wait_async(lambda: player.connection_state is ConnectionState.PASSIVE)
            get_lock = player._get_session_lock
            second: List[asyncio.Future[None]] = []

            class Lock:
                async def __aenter__(self) -> None:
                    if not player.is_running and len(second) == 0:
                        second.append(asyncio.ensure_future(player.connect()))
                        await wait_async(lambda: player._session._is_running and player.is_running)
                    _ = await get_lock().acquire()

                async def __aexit__(self, *_args: object) -> None:
                    get_lock().release()

            monkeypatch.setattr(player, '_get_session_lock', Lock)
            await player.disconnect()
            await first
            if len(second) == 0:
                second.append(asyncio.ensure_future(player.connect()))
            await wait_async(lambda: player.latest_state is not None)
            await wait_async(lambda: player.connection_state is ConnectionState.PASSIVE)
            await player.disconnect()
            await second[0]

        asyncio.run(asyncio.wait_for(run(), LONG_WAIT / 2))


class TestPrivacy:
    def test_broken_recorder_is_turned_off(
        self, kind: str, server: FakeYnisonServer, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        driver = make_remote_driver(kind, server)
        driver.client.record_frames(FrameRecorder(tmp_path / 'missing' / 'frames.jsonl'))

        with caplog.at_level(logging.WARNING, logger='yandex_music.ynison'):
            start(driver)
        driver.close()

        assert server.state_count == 1
        assert [record.name for record in caplog.records].count('yandex_music.ynison') == 1

    def test_redirect_ticket_is_hidden(self) -> None:
        client = YnisonPlayer('fake-token', RecordingHandler(), DeviceProfile('Test Player'))

        with pytest.raises(YnisonError, match='session_id') as info:
            _ = client._parse_redirect_frame(json.dumps({'host': 'fake-host', 'redirect_ticket': 'secret-ticket'}))

        assert 'secret-ticket' not in str(info.value)

    @pytest.mark.parametrize('frame', ['secret-frame', '["secret-frame"]', '"secret-frame"'])
    def test_broken_frame_is_not_in_error(self, frame: str) -> None:
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)

        with pytest.raises(YnisonError, match='Некорректный фрейм') as info:
            _ = client._load_frame(frame)

        assert 'secret' not in str(info.value)
        assert info.value.__cause__ is None
        assert info.value.__context__ is None

    def test_invalid_value_is_not_in_error(self) -> None:
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)

        with pytest.raises(YnisonError, match='PutYnisonStateResponse: ValueError') as info:
            _ = client._decode_frame(json.dumps({'timestamp_ms': 'secret-value'}))

        assert 'secret' not in ''.join(traceback.format_exception(None, info.value, None))
        assert info.value.__context__ is None

    @pytest.mark.parametrize('padding', [0, 500])
    def test_debug_log_has_no_secrets(
        self, kind: str, server: FakeYnisonServer, caplog: pytest.LogCaptureFixture, padding: int
    ) -> None:
        redirect = RedirectResponse(host=f'127.0.0.1:{server.port}', redirect_ticket='secret-ticket', session_id=123)
        server.redirect_frames.append(json.dumps({'padding': 'x' * padding, **redirect.to_dict()}))
        caplog.set_level(logging.DEBUG)

        driver = make_remote_driver(kind, server)
        driver.client.update_token('secret-token')
        start(driver)
        driver.call('pause')
        _ = server.wait_received('updatePlayingStatus')
        server.redirect_frames.append(json.dumps(redirect.to_dict()))
        server._state_connections[-1].close()
        server.wait_for(lambda: server.state_count == 2, LONG_WAIT)
        driver.close()

        records = [record for record in caplog.records if not record.name.startswith('websockets.server')]
        text = '\n'.join(logging.Formatter().format(record) for record in records)
        assert [secret for secret in ('secret-ticket', 'secret-token', 'cket"') if secret in text] == []
        assert 'Authorization: <скрыто>' in text
        assert 'Sec-WebSocket-Protocol: <скрыто>' in text
        assert 'connection is OPEN' in text
        assert '> TEXT' in text
        assert text.count('Authorization: <скрыто>') == 4


class BrokenRecorder(FrameRecorder):
    """Рекордер, которому негде сохранить файл."""

    def __init__(self) -> None:
        super().__init__('unused')
        self.count = 0

    @override
    def record_request(self, frame: str) -> None:
        self.count += 1
        raise OSError('disk is full')

    record_response = record_request


class TestRecorderFailure:
    def test_reported_once(self, remote: Driver, shared: SharedState, server: FakeYnisonServer) -> None:
        errors: List[YnisonError] = []
        _ = remote.client.on_error(errors.append)
        recorder = BrokenRecorder()
        remote.client.record_frames(recorder)

        remote.call('pause')
        remote.call('play')
        wait_until(lambda: len(errors) > 0, LONG_WAIT)
        wait_until(lambda: not remote.client._session.has_pending_edits(), LONG_WAIT)

        assert recorder.count == 1
        assert len(errors) == 1
        assert isinstance(errors[0].__cause__, OSError)
        assert server.state_count == 1
        assert not shared.state.player_state.status.paused


REBALANCE_FRAME = json.dumps({'error': {'message': 'fake', 'details': {'ynison-error-code': '300100001'}}})


class TestRebalance:
    @pytest.fixture
    def make_limited(self, kind: str, server: FakeYnisonServer) -> Iterator[Callable[[int], Driver]]:
        drivers: List[Driver] = []

        def make(limit: int) -> Driver:
            driver = make_remote_driver(kind, server)
            driver.client._max_reconnect_attempts = limit
            drivers.append(driver)
            return driver

        yield make
        for driver in drivers:
            driver.close()

    def test_connection_is_kept_without_attempts(
        self, make_limited: Callable[[int], Driver], server: FakeYnisonServer, shared: SharedState
    ) -> None:
        driver = make_limited(0)
        errors: List[YnisonError] = []
        _ = driver.client.on_error(errors.append)
        start(driver)

        for count in (1, 2):
            server.push(REBALANCE_FRAME)
            wait_until(lambda expected=count: len(errors) == expected, LONG_WAIT)
        driver.call('pause')
        server.wait_for(lambda: shared.state.player_state.status.paused, LONG_WAIT)

        assert server.state_count == 1
        assert driver.client.is_running

    def test_series_is_limited(self, make_limited: Callable[[int], Driver], server: FakeYnisonServer) -> None:
        server.default_state_script = send_frames_then_wait(make_state(seq=1).to_json(), REBALANCE_FRAME)
        driver = make_limited(2)
        driver.start()

        error = driver.join()

        assert isinstance(error, YnisonServerError)
        assert server.state_count == 4

    def test_first_parse_error_is_cause_of_timeout(self, kind: str, server: FakeYnisonServer) -> None:
        server.default_state_script = send_frames_then_wait(json.dumps({'player_state': 'fake'}))
        client = make_remote_driver(kind, server).client

        async def enter_async(async_client: YnisonClientAsync) -> None:
            async with async_client.session(1):
                pass

        def enter() -> None:
            if isinstance(client, YnisonClientAsync):
                asyncio.run(enter_async(client))
                return
            with client.session(1):
                pass

        with pytest.raises(YnisonTimeoutError) as info:
            enter()

        assert 'Не удалось разобрать' in str(info.value.__cause__)


class TestUnstableConnection:
    def test_closing_server_is_not_flooded(
        self, kind: str, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 60_000])
        server.default_state_script = send_frames_then_close(make_state(seq=1).to_json())
        driver = make_remote_driver(kind, server)
        errors: List[YnisonError] = []
        _ = driver.client.on_error(errors.append)
        driver.start()
        wait_until(lambda: len(errors) == 2, LONG_WAIT)
        time.sleep(0.5)
        driver.close()

        assert server.redirect_count == 2


class TestRedirectFailures:
    @pytest.mark.parametrize('limit', [0, 1, 2])
    def test_rebalance_is_counted(self, kind: str, server: FakeYnisonServer, limit: int) -> None:
        refusal = json.dumps({'error': {'message': 'fake', 'http_code': 503}})
        server.redirect_frames.extend([REBALANCE_FRAME, refusal] * 5)
        driver = make_remote_driver(kind, server)
        driver.client._max_reconnect_attempts = limit
        driver.start()

        error = driver.join()
        driver.close()

        assert isinstance(error, YnisonServerError)
        assert server.redirect_count == limit + 1


class TestSendFailure:
    def test_calls_survive(self, player: Driver, handler: FailingHandler, monkeypatch: pytest.MonkeyPatch) -> None:
        errors: List[YnisonError] = []
        _ = player.client.on_error(errors.append)
        activate(player, handler)
        handler.failures = [('load', ValueError('fake'))]
        dump = player.client._dump_payload
        load = handler.load
        is_broken = [False]

        def load_and_break(item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
            is_broken[0] = len(handler.failures) > 0
            return load(item, position_ms, paused)

        def dump_once(payload: Dict[str, object]) -> str:
            if is_broken[0]:
                is_broken[0] = False
                raise TypeError('fake')
            return dump(payload)

        monkeypatch.setattr(handler, 'load', load_and_break)
        monkeypatch.setattr(player.client, '_dump_payload', dump_once)
        player.call('next_track')
        wait_until(lambda: any(isinstance(error.__cause__, TypeError) for error in errors), LONG_WAIT)
        handler.calls.clear()
        player.call('set_volume', 0.1)

        wait_until(lambda: 'volume' in handler.get_names(), LONG_WAIT)


class TestRepeatedCancel:
    @pytest.mark.parametrize('count', [1, 2, 3])
    def test_stop_is_called(self, server: FakeYnisonServer, handler: FailingHandler, count: int) -> None:
        async def run() -> None:
            player = make_async_player(server, handler)
            task = asyncio.ensure_future(player.connect())
            await activate_async(player, handler)
            async with player._get_session_lock():
                for _ in range(count):
                    _ = task.cancel()
                    _ = await asyncio.wait({task}, timeout=0.05)
            _ = await asyncio.wait({task}, timeout=LONG_WAIT)

            assert task.cancelled()
            assert handler.get_names().count('stop') == 1
            assert not player.is_running

        asyncio.run(run())

    def test_cancel_with_redirect_is_not_lost(self, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch) -> None:
        open_async = _transport.open_async

        async def run() -> None:
            async def open_and_watch(
                uri: str,
                headers: Dict[str, str],
                subprotocols: List[str],
                ping_interval: Optional[float] = None,
                ping_timeout: Optional[float] = None,
            ) -> _transport.AsyncConnection:
                connection = await open_async(uri, headers, subprotocols, ping_interval, ping_timeout)
                receive = connection.recv

                async def receive_and_cancel() -> Union[str, bytes]:
                    message = await receive()
                    _ = task.cancel()
                    return message

                monkeypatch.setattr(_transport, 'open_async', open_async)
                monkeypatch.setattr(connection, 'recv', receive_and_cancel)
                return connection

            client = server.patch_client(YnisonClientAsync('fake-token', device_id=CLIENT_DEVICE_ID))
            monkeypatch.setattr(_transport, 'open_async', open_and_watch)
            task = asyncio.ensure_future(client.connect())
            _ = await asyncio.wait({task}, timeout=2)

            assert task.cancelled()
            assert not client.is_running

        asyncio.run(run())


class TestProviderCancel:
    class CancelledProvider(FakeProviderAsync):
        @override
        async def build(self, source: Source, options: StartOptions) -> Queue:
            raise asyncio.CancelledError

        @override
        async def extend(self, queue: Queue) -> List[QueueItem]:
            raise asyncio.CancelledError

    def test_is_reported(self, server: FakeYnisonServer, handler: FailingHandler) -> None:
        async def run() -> None:
            player = make_async_player(server, handler)
            player._queue_provider = self.CancelledProvider()
            player._session._has_queue_provider = True
            errors: List[YnisonError] = []
            _ = player.on_error(errors.append)
            task = asyncio.ensure_future(player.connect())
            await activate_async(player, handler)

            with pytest.raises(YnisonError) as info:
                await player.start(Source.album('fake'))
            assert isinstance(info.value.__cause__, asyncio.CancelledError)
            player._start_build(StartCommand(Source.album('fake'), StartOptions()))
            await wait_async(lambda: len(errors) == 1)
            player._start_extension(player.playback_state.queue)
            await wait_async(lambda: len(errors) == 2)

            await player.disconnect()
            await task

        asyncio.run(run())

    def test_cancelled_start_is_not_an_error(self, server: FakeYnisonServer, handler: FailingHandler) -> None:
        class EndlessProvider(FakeProviderAsync):
            is_cancelled = False

            @override
            async def build(self, source: Source, options: StartOptions) -> Queue:
                entered.set()
                try:
                    _ = await asyncio.Event().wait()
                except asyncio.CancelledError:
                    self.is_cancelled = True
                    raise
                return Queue()

        entered = threading.Event()

        async def run() -> None:
            provider = EndlessProvider()
            player = make_async_player(server, handler)
            player._queue_provider = provider
            player._session._has_queue_provider = True
            errors: List[YnisonError] = []
            _ = player.on_error(errors.append)
            task = asyncio.ensure_future(player.connect())
            await activate_async(player, handler)

            starting = asyncio.ensure_future(player.start(Source.album('fake')))
            await wait_async(entered.is_set)
            _ = starting.cancel()
            with pytest.raises(asyncio.CancelledError):
                await starting
            await wait_async(lambda: provider.is_cancelled)

            assert starting.cancelled()
            assert errors == []
            assert player.is_running
            await player.disconnect()
            await task

        asyncio.run(run())


class SilentPort:
    """Принимает TCP-соединения и не отвечает на handshake."""

    def __init__(self) -> None:
        self._socket = socket.socket()
        self._socket.bind(('127.0.0.1', 0))
        self._socket.listen()
        self.uri = f'ws://127.0.0.1:{self._socket.getsockname()[1]}'

    def wait_client(self) -> socket.socket:
        self._socket.settimeout(LONG_WAIT)
        return self._socket.accept()[0]

    def close(self) -> None:
        self._socket.close()


class TestDisconnectWhileOpening:
    @pytest.mark.parametrize('stage', ['_redirect_uri', '_state_uri'])
    def test_is_fast(self, kind: str, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch, stage: str) -> None:
        def get_uri(*_args: object) -> str:
            return port.uri

        monkeypatch.setattr(_transport, '_OPEN_TIMEOUT', LONG_WAIT)
        port = SilentPort()
        driver = make_remote_driver(kind, server)
        monkeypatch.setattr(driver.client, stage, get_uri)
        driver.start()
        accepted = port.wait_client()

        driver.call('disconnect')
        error = driver.join()
        driver.close()
        accepted.close()
        port.close()

        assert error is None
        assert not driver.client.is_running

    def test_opened_connection_is_closed_on_cancel(
        self, server: FakeYnisonServer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        opened: List[_transport.AsyncConnection] = []
        open_async = _transport.open_async

        async def run() -> None:
            async def open_and_cancel(
                uri: str,
                headers: Dict[str, str],
                subprotocols: List[str],
                ping_interval: Optional[float] = None,
                ping_timeout: Optional[float] = None,
            ) -> _transport.AsyncConnection:
                connection = await open_async(uri, headers, subprotocols, ping_interval, ping_timeout)
                opened.append(connection)
                if len(opened) == 2:
                    _ = task.cancel()
                return connection

            monkeypatch.setattr(_transport, 'open_async', open_and_cancel)
            client = server.patch_client(YnisonClientAsync('fake-token', device_id=CLIENT_DEVICE_ID))
            task = asyncio.ensure_future(client.connect())
            _ = await asyncio.wait({task}, timeout=LONG_WAIT)
            assert task.cancelled()
            await opened[1].wait_closed()

        asyncio.run(asyncio.wait_for(run(), LONG_WAIT))


class Gate:
    """Задерживает сборку источников, пока тест не разрешит продолжить."""

    def __init__(self) -> None:
        self.entered = threading.Event()
        self.opened = threading.Event()

    def wait(self, source: Source) -> None:
        if source.id == 'slow':
            self.entered.set()
            assert self.opened.wait(LONG_WAIT)


class GatedProvider(FakeProvider):
    def __init__(self, gate: Gate) -> None:
        self._gate = gate

    @override
    def build(self, source: Source, options: StartOptions) -> Queue:
        self._gate.wait(source)
        return super().build(source, options)


class GatedProviderAsync(FakeProviderAsync):
    def __init__(self, gate: Gate) -> None:
        self._gate = gate

    @override
    async def build(self, source: Source, options: StartOptions) -> Queue:
        await asyncio.get_event_loop().run_in_executor(None, self._gate.wait, source)
        return await super().build(source, options)


class TestLateBuild:
    @pytest.fixture
    def gate(self, player: Driver) -> Iterator[Gate]:
        gate = Gate()
        if isinstance(player.client, YnisonClientAsync):
            player.client._queue_provider = GatedProviderAsync(gate)
        else:
            player.client._queue_provider = GatedProvider(gate)
        yield gate
        gate.opened.set()

    @staticmethod
    def start_slow(player: Driver, gate: Gate) -> 'Future[None]':
        result: Future[None] = Future()

        def run() -> None:
            try:
                player.call('start', Source.album('slow'))
            except YnisonError as e:
                result.set_exception(e)
            else:
                result.set_result(None)

        threading.Thread(target=run, daemon=True).start()
        assert gate.entered.wait(LONG_WAIT)

        return result

    def test_newer_start_wins(self, player: Driver, handler: FailingHandler, gate: Gate) -> None:
        activate(player, handler)
        slow = self.start_slow(player, gate)
        player.call('start', Source.album('fast'))
        gate.opened.set()

        assert isinstance(slow.exception(LONG_WAIT), YnisonConflictError)
        assert player.client.playback_state.queue.items[0].id == 'fast-0'

    def test_newer_queue_wins(self, player: Driver, handler: FailingHandler, gate: Gate) -> None:
        activate(player, handler)
        slow = self.start_slow(player, gate)
        player.call('play_queue', Queue.from_items((QueueItem(id='own'),)))
        gate.opened.set()

        assert isinstance(slow.exception(LONG_WAIT), YnisonConflictError)
        assert player.client.playback_state.queue.items[0].id == 'own'

    def test_device_changed(
        self, player: Driver, handler: FailingHandler, gate: Gate, server: FakeYnisonServer
    ) -> None:
        activate(player, handler)
        slow = self.start_slow(player, gate)
        player.call('transfer_to', PLAYER_DEVICE_ID)
        wait_until(lambda: player.client.connection_state is ConnectionState.PASSIVE, LONG_WAIT)
        count = len(server.received)
        gate.opened.set()

        assert isinstance(slow.exception(LONG_WAIT), YnisonConflictError)
        assert len(server.received) == count

    def test_start_after_activate(self, player: Driver, gate: Gate) -> None:
        player.call('activate')
        slow = self.start_slow(player, gate)
        wait_until(lambda: player.client.playback_state.active_device_id == CLIENT_DEVICE_ID, LONG_WAIT)
        gate.opened.set()

        assert slow.exception(LONG_WAIT) is None
        assert player.client.playback_state.queue.items[0].id == 'slow-0'

    def test_start_right_after_activate(self, server: FakeYnisonServer, handler: FailingHandler) -> None:
        async def run() -> None:
            gate = Gate()
            player = make_async_player(server, handler)
            player._queue_provider = GatedProviderAsync(gate)
            player._session._has_queue_provider = True
            task = asyncio.ensure_future(player.connect())
            await wait_async(lambda: player.connection_state is ConnectionState.PASSIVE)
            await player.activate()
            starting = asyncio.ensure_future(player.start(Source.album('slow')))
            await wait_async(lambda: player.playback_state.active_device_id == CLIENT_DEVICE_ID)
            gate.opened.set()
            await starting

            assert player.playback_state.queue.items[0].id == 'slow-0'
            await player.disconnect()
            await task

        asyncio.run(run())

    def test_track_change_keeps_build(self, player: Driver, handler: FailingHandler, gate: Gate) -> None:
        activate(player, handler)
        slow = self.start_slow(player, gate)
        player.call('next_track')
        gate.opened.set()

        assert slow.exception(LONG_WAIT) is None
        assert player.client.playback_state.queue.items[0].id == 'slow-0'

    @pytest.mark.parametrize('is_extended', [True, False])
    def test_queue_changed_by_other_device(
        self, remote: Driver, server: FakeYnisonServer, shared: SharedState, is_extended: bool
    ) -> None:
        gate = Gate()
        client = remote.client
        client._session._has_queue_provider = True
        if isinstance(client, YnisonClientAsync):
            client._queue_provider = GatedProviderAsync(gate)
        else:
            client._queue_provider = GatedProvider(gate)
        slow = self.start_slow(remote, gate)

        queue = shared.state.player_state.player_queue
        added = make_queue(9).playable_list[-1]
        queue.playable_list = [*queue.playable_list, added] if is_extended else [added]
        queue.version = messages.new_version(PLAYER_DEVICE_ID)
        shared.push(server)
        size = len(queue.playable_list)
        wait_until(lambda: len(client.playback_state.queue.items) == size, LONG_WAIT)
        gate.opened.set()

        assert isinstance(slow.exception(LONG_WAIT), YnisonConflictError) is not is_extended

    def test_same_tracks_from_other_source(self, remote: Driver, server: FakeYnisonServer, shared: SharedState) -> None:
        gate = Gate()
        client = remote.client
        client._session._has_queue_provider = True
        if isinstance(client, YnisonClientAsync):
            client._queue_provider = GatedProviderAsync(gate)
        else:
            client._queue_provider = GatedProvider(gate)
        slow = self.start_slow(remote, gate)

        with shared.edit(server) as state:
            state.player_state.player_queue.entity_id = 'other'
            state.player_state.player_queue.version = messages.new_version(PLAYER_DEVICE_ID)

        def is_changed() -> bool:
            source = client.playback_state.queue.source
            return source is not None and source.id == 'other'

        wait_until(is_changed, LONG_WAIT)
        gate.opened.set()

        assert isinstance(slow.exception(LONG_WAIT), YnisonConflictError)

    def test_forwarded_start(self, player: Driver, handler: FailingHandler, gate: Gate) -> None:
        errors: List[YnisonError] = []
        _ = player.client.on_error(errors.append)
        activate(player, handler)
        command = StartCommand(Source.album('slow'), StartOptions())
        client = player.client
        if isinstance(client, YnisonClientAsync):
            assert isinstance(player, AsyncDriver)
            _ = player._loop.call_soon_threadsafe(client._start_build, command)
        else:
            client._start_build(command)
        assert gate.entered.wait(LONG_WAIT)
        player.call('start', Source.album('fast'))
        gate.opened.set()

        wait_until(lambda: len(errors) > 0, LONG_WAIT)
        assert isinstance(errors[0], YnisonConflictError)
        assert client.playback_state.queue.items[0].id == 'fast-0'


class TestReportFinished:
    def test_late_report_is_ignored(self, player: Driver, handler: FailingHandler) -> None:
        activate(player, handler)
        client = player.client
        old = client.playback_state.queue.current_item
        player.call('next_track')
        wait_until(lambda: client._session._loading is None, LONG_WAIT)

        player.call('report_finished', old)
        assert client.playback_state.queue.current_index == 1

        player.call('report_finished', client.playback_state.queue.current_item)
        assert client.playback_state.queue.current_index == 2


class TestUnansweredCommands:
    @pytest.mark.parametrize('is_abrupt', [False, True])
    def test_remote(self, remote: Driver, server: FakeYnisonServer, shared: SharedState, is_abrupt: bool) -> None:
        errors: List[YnisonError] = []
        _ = remote.client.on_error(errors.append)
        shared.is_muted = True
        remote.call('pause')
        remote.call('next_track')
        remote.call('seek', 5000)
        remote.call('set_volume', 0.4)
        server.wait_for(lambda: len(server.received) == 5, LONG_WAIT)
        server.reject_http_status = 503
        if is_abrupt:
            server._state_connections[-1].close_socket()
        else:
            server._state_connections[-1].close()
        wait_until(lambda: len(errors) >= 2, LONG_WAIT)
        shared.is_muted = False
        server.reject_http_status = None
        wait_until(lambda: remote.client.connection_state is ConnectionState.PASSIVE, LONG_WAIT)
        remote.call('set_volume', 0.3, PLAYER_DEVICE_ID)
        server.wait_for(lambda: len(server.received) == 7, LONG_WAIT)

        assert str(errors[0]).endswith('команд без ответа: 4')
        assert not any('без ответа' in str(error) for error in errors[1:])
        assert ['updateFullState' in str(message) for message in server.received[5:]] == [True, False]

    def test_player(
        self, player: Driver, handler: FailingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        errors: List[YnisonError] = []
        activate(player, handler)
        _ = player.client.on_error(errors.append)
        shared.is_muted = True
        player.call('pause')
        player.call('next_track')
        server._state_connections[-1].close()
        wait_until(lambda: len(errors) > 0, LONG_WAIT)

        assert 'без ответа' not in str(errors[0])
