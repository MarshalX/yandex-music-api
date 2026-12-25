"""Отдача активности во время сборки очереди, обрыва связи и отключения."""

import asyncio
import threading
import time
from typing import TYPE_CHECKING, Iterator, List, Optional, Union

import pytest
from typing_extensions import override

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import NetworkError, YnisonConnectionClosedError, YnisonError
from yandex_music.ynison import YnisonClientAsync
from yandex_music.ynison._core.commands import StartCommand
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison._protocol.v2_start import encode_start
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import ConnectionState, Queue, QueueItem, Source, StartOptions

from .ynison_backends import Backend, V1Backend, V2Backend, make_protocol_player, make_shared_v1
from .ynison_drivers import Driver, FakeProvider, FakeProviderAsync
from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, FakeYnisonServer, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2, SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler

if TYPE_CHECKING:
    from websockets.sync.server import ServerConnection

TIMEOUT = 5.0


class Gate:
    """Задерживает сборку очереди и решает, чем она закончится."""

    def __init__(self) -> None:
        self.started = threading.Event()
        self.allowed = threading.Event()
        self.error: Optional[Exception] = None

    def finish(self) -> None:
        if self.error is not None:
            raise self.error


class SlowProvider(FakeProvider):
    def __init__(self, gate: Gate) -> None:
        self.gate = gate

    @override
    def build(self, source: Source, options: StartOptions) -> Queue:
        self.gate.started.set()
        assert self.gate.allowed.wait(TIMEOUT)
        self.gate.finish()

        return super().build(source, options)


class SlowProviderAsync(FakeProviderAsync):
    def __init__(self, gate: Gate) -> None:
        self.gate = gate

    @override
    async def build(self, source: Source, options: StartOptions) -> Queue:
        self.gate.started.set()
        try:
            _ = await asyncio.get_running_loop().run_in_executor(None, self.gate.allowed.wait, TIMEOUT)
        except asyncio.CancelledError:
            self.gate.finish()
            raise
        self.gate.finish()

        return await super().build(source, options)


class Start:
    """Вызывает `start()` в фоне и запоминает исключение."""

    def __init__(self, player: Driver) -> None:
        self.errors: List[BaseException] = []
        self._player = player
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self) -> None:
        try:
            self._player.call('start', Source.album('77'))
        except BaseException as e:  # noqa: BLE001
            self.errors.append(e)

    def join(self) -> None:
        self._thread.join(TIMEOUT)
        assert not self._thread.is_alive()


@pytest.fixture(params=['v1', 'v2'])
def protocol(request: pytest.FixtureRequest) -> ProtocolName:
    return 'v1' if request.param == 'v1' else 'v2'


@pytest.fixture
def shared_v2() -> SharedStateV2:
    return SharedStateV2(make_v2_state())


@pytest.fixture
def server(shared_v2: SharedStateV2) -> Iterator[FakeYnisonServerV2]:
    fake = FakeYnisonServerV2(shared_v2.script)
    yield fake
    fake.close()


@pytest.fixture
def backend(protocol: ProtocolName, server: FakeYnisonServerV2, shared_v2: SharedStateV2) -> Backend:
    if protocol == 'v2':
        return V2Backend(server, shared_v2)

    shared = make_shared_v1()
    server.default_state_script = shared.script

    return V1Backend(server, shared)


@pytest.fixture
def handler() -> RecordingHandler:
    return RecordingHandler()


@pytest.fixture
def gate() -> Iterator[Gate]:
    gate = Gate()
    yield gate
    gate.allowed.set()


@pytest.fixture(params=['sync', 'async'])
def passive(
    request: pytest.FixtureRequest,
    protocol: ProtocolName,
    server: FakeYnisonServerV2,
    backend: Backend,
    handler: RecordingHandler,
    gate: Gate,
) -> Iterator[Driver]:
    """Пассивный плеер. Активно другое устройство."""
    driver = make_protocol_player(str(request.param), server, handler, protocol)
    provider: Union[SlowProvider, SlowProviderAsync]
    if isinstance(driver.client, YnisonClientAsync):
        provider = driver.client._queue_provider = SlowProviderAsync(gate)
    else:
        provider = driver.client._queue_provider = SlowProvider(gate)
    assert provider.gate is gate
    backend.set_active(PLAYER_DEVICE_ID, notify=False)
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
    yield driver
    gate.allowed.set()
    driver.close()


@pytest.fixture
def player(passive: Driver, backend: Backend) -> Driver:
    """Пассивный плеер, активных устройств нет."""
    backend.set_active(None)
    wait_until(lambda: passive.client.playback_state.active_device_id is None)

    return passive


@pytest.fixture
def active(player: Driver, handler: RecordingHandler) -> Driver:
    player.call('play_queue', Queue.from_items((QueueItem(id='old'),)))
    wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: ('load', 'old') in [call[:2] for call in handler.calls])

    return player


def skip_frame(_update: ServerUpdate) -> SessionOutput:
    return SessionOutput()


def get_loads(handler: RecordingHandler) -> List[object]:
    return [call[1] for call in handler.calls if call[0] == 'load']


@pytest.mark.parametrize('error', [YnisonError('fake'), NetworkError('fake'), ValueError('fake')])
def test_provider_error_after_release(
    player: Driver, handler: RecordingHandler, gate: Gate, caplog: pytest.LogCaptureFixture, error: Exception
) -> None:
    gate.error = error
    start = Start(player)
    assert gate.started.wait(TIMEOUT)
    player.call('release')
    gate.allowed.set()
    start.join()

    assert start.errors == []
    assert get_loads(handler) == []
    assert any('queue_provider' in record.getMessage() and 'fake' in record.getMessage() for record in caplog.records)


def test_provider_error_without_release(player: Driver, gate: Gate) -> None:
    gate.error = NetworkError('fake')
    start = Start(player)
    assert gate.started.wait(TIMEOUT)
    gate.allowed.set()
    start.join()

    assert [type(error) for error in start.errors] == [NetworkError]


def test_disconnect_after_release(player: Driver, handler: RecordingHandler, gate: Gate) -> None:
    start = Start(player)
    assert gate.started.wait(TIMEOUT)
    player.call('release')
    player.call('disconnect')
    assert player.join() is None
    gate.allowed.set()
    start.join()

    assert start.errors == []
    assert get_loads(handler) == []


@pytest.mark.parametrize('protocol', ['v1'], indirect=True)
def test_start_for_other_device_is_kept(passive: Driver, backend: Backend, gate: Gate) -> None:
    start = Start(passive)
    assert gate.started.wait(TIMEOUT)
    passive.call('release')
    gate.allowed.set()
    start.join()

    assert start.errors == []
    wait_until(lambda: backend.track_ids == ['77-0', '77-1'])
    assert backend.active_device_id == PLAYER_DEVICE_ID


def test_connection_is_lost_before_answer(
    active: Driver,
    server: FakeYnisonServerV2,
    backend: Backend,
    handler: RecordingHandler,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = active.client._session
    receive = session.receive
    connection = active.client._connection

    def skip_until_reconnect(update: ServerUpdate) -> SessionOutput:
        return receive(update) if active.client._connection is not connection else SessionOutput()

    handler.calls.clear()
    monkeypatch.setattr(session, 'receive', skip_until_reconnect)
    active.call('release')
    time.sleep(0.05)
    assert session.is_active
    server._state_connections[-1].close()
    wait_until(lambda: not session.is_active)
    monkeypatch.undo()

    wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)
    wait_until(lambda: backend.active_device_id is None)
    time.sleep(0.05)

    assert active.client.connection_state is ConnectionState.PASSIVE
    assert get_loads(handler) == []


@pytest.mark.parametrize('protocol', ['v2'], indirect=True)
@pytest.mark.parametrize('error', [None, NetworkError('fake')])
def test_forwarded_start_is_cancelled(
    active: Driver,
    server: FakeYnisonServerV2,
    shared_v2: SharedStateV2,
    handler: RecordingHandler,
    gate: Gate,
    error: Optional[Exception],
) -> None:
    errors: List[YnisonError] = []
    _ = active.client.on_error(errors.append)
    handler.calls.clear()
    gate.error = error
    request = encode_start(StartCommand(Source.album('77'), StartOptions()))
    shared_v2.forward(server, v2.PlayerCommand(perform_playback_request=request))
    assert gate.started.wait(TIMEOUT)
    active.call('release')
    gate.allowed.set()
    wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)
    time.sleep(0.05)

    assert errors == []
    assert get_loads(handler) == []
    assert shared_v2.state.active_device_id is None


def test_failed_release_changes_nothing(
    active: Driver,
    server: FakeYnisonServerV2,
    backend: Backend,
    handler: RecordingHandler,
    gate: Gate,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(active.client, '_READY_TIMEOUT', 0.05)
    scripts = server.default_state_script, server.v2_script
    silence = threading.Event()

    def stay_silent(_ws: 'ServerConnection', _server: FakeYnisonServer) -> None:
        _ = silence.wait(TIMEOUT)

    server.default_state_script = stay_silent
    server.v2_script = stay_silent
    start = Start(active)
    assert gate.started.wait(TIMEOUT)
    server._state_connections[-1].close()
    wait_until(lambda: active.client.connection_state is ConnectionState.CONNECTING)
    handler.calls.clear()

    with pytest.raises(YnisonConnectionClosedError):
        active.call('release')
    assert handler.calls == []
    assert not active.client.playback_state.status.paused

    gate.allowed.set()
    start.join()
    server.default_state_script, server.v2_script = scripts
    silence.set()
    server._state_connections[-1].close()

    assert start.errors == []
    wait_until(lambda: get_loads(handler) == ['77-0'])
    wait_until(lambda: backend.active_device_id == CLIENT_DEVICE_ID and backend.track_ids == ['77-0', '77-1'])


def test_undelivered_release_changes_nothing(
    active: Driver, handler: RecordingHandler, gate: Gate, monkeypatch: pytest.MonkeyPatch
) -> None:
    start = Start(active)
    assert gate.started.wait(TIMEOUT)
    handler.calls.clear()

    def fail(_payload: object) -> str:
        raise YnisonConnectionClosedError('fake')

    with monkeypatch.context() as patch:
        patch.setattr(active.client, '_dump_payload', fail)
        with pytest.raises(YnisonConnectionClosedError):
            active.call('release')
    time.sleep(0.05)

    assert handler.calls == []
    assert not active.client.playback_state.status.paused
    assert not active.client._session.is_releasing

    gate.allowed.set()
    start.join()

    assert start.errors == []
    wait_until(lambda: get_loads(handler) == ['77-0'])


@pytest.mark.parametrize('name', ['play_queue', 'activate'])
def test_release_after_disconnect(
    player: Driver, handler: RecordingHandler, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    monkeypatch.setattr(player.client._session, 'receive', skip_frame)
    arguments = (Queue.from_items((QueueItem(id='a'),)),) if name == 'play_queue' else ()
    player.call(name, *arguments)
    player.call('disconnect')
    player.call('release')
    assert player.join() is None
    player.call('release')

    assert get_loads(handler) == []
    assert player.client.connection_state is ConnectionState.DISCONNECTED


def test_release_of_active_player_after_disconnect(active: Driver) -> None:
    active.call('disconnect')
    active.call('release')
    assert active.join() is None
    active.call('release')


@pytest.mark.parametrize('passive', ['async'], indirect=True)
def test_release_cancels_hanging_provider(player: Driver, gate: Gate) -> None:
    client = player.client
    assert isinstance(client, YnisonClientAsync)
    start = Start(player)
    assert gate.started.wait(TIMEOUT)
    building = client._building
    assert building is not None
    player.call('release')
    start.join()

    assert not gate.allowed.is_set()
    assert start.errors == []
    assert building.cancelled()
