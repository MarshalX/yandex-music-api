import abc
import asyncio
import threading
import time
from dataclasses import replace
from typing import Iterator, List, Optional, Sequence, Union

import pytest
from typing_extensions import override

pytest.importorskip('betterproto')
pytest.importorskip('websockets')
pytest.importorskip('aiohttp')

from yandex_music.exceptions import BadRequestError, NetworkError, TimedOutError, YnisonError, YnisonServerError
from yandex_music.ynison import YnisonPlayer, YnisonPlayerAsync, _base
from yandex_music.ynison._base import is_connection_error
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    PauseCommand,
    PlayQueueCommand,
)
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.playback import (
    ConnectionState,
    DeviceProfile,
    Queue,
    QueueItem,
    Source,
    StartOptions,
    WaveSession,
)

from .test_ynison_rejected_connect import RejectingState, RejectingStateV1
from .ynison_backends import make_protocol_player
from .ynison_drivers import AsyncDriver, Driver, FakeProvider, FakeProviderAsync, SyncDriver
from .ynison_fake_clock import FakeClock
from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    FakeYnisonServer,
    SharedState,
    make_playing_status,
    make_state,
    wait_until,
)
from .ynison_fake_server_v2 import FakeYnisonServerV2
from .ynison_session_harness import RecordingHandler, SessionHarness, foreign_version, own_state


def _make_wave() -> Queue:
    source = Source.wave(['fake:seed'])
    items = [QueueItem('w0', duration_ms=180_000)]

    return Queue.from_items(items, source=source, wave=WaveSession('fake', source.seeds))


def _fail(harness: SessionHarness, requested: Queue) -> Optional[int]:
    output = harness.run(harness.session.fail_extension(requested))

    return output.extend_delay_sec if output.extend is not None else None


class TestSession:
    @pytest.fixture
    def harness(self) -> SessionHarness:
        harness = SessionHarness(has_queue_provider=True)
        harness.become_active()
        _ = harness.run(harness.session.execute(PlayQueueCommand(_make_wave())))

        return harness

    @pytest.fixture
    def requested(self, harness: SessionHarness) -> Queue:
        assert harness.output.extend is not None

        return harness.output.extend

    def test_delay_grows(self, harness: SessionHarness, requested: Queue) -> None:
        assert [_fail(harness, requested) for _ in range(7)] == [1, 2, 4, 8, 16, 30, 30]
        assert not harness.session.state.status.paused

        _ = harness.run(harness.session.extend_queue(requested, (QueueItem('w1'),)))
        _ = harness.run(harness.session.report_finished())

        assert harness.calls[-1] == ('load', 'w1', 0, False)

    def test_starved_player_continues(self, harness: SessionHarness, requested: Queue) -> None:
        _ = harness.run(harness.session.report_finished())
        harness.clear()

        assert _fail(harness, requested) == 1
        assert harness.session.state.status.paused
        assert harness.last.update_playing_status.playing_status.paused

        assert _fail(harness, requested) == 2
        _ = harness.run(harness.session.extend_queue(requested, (QueueItem('w1'),)))

        assert harness.calls[-1] == ('load', 'w1', 0, False)
        assert not harness.last.update_player_state.player_state.status.paused

    def test_retries_stop_after_timeout(self, harness: SessionHarness, requested: Queue) -> None:
        _ = harness.run(harness.session.report_finished())
        assert _fail(harness, requested) == 1
        harness.advance(300_000)

        assert _fail(harness, requested) is None
        assert not harness.session.needs_extension(requested)

    def test_user_pause_stops_retries(self, harness: SessionHarness, requested: Queue) -> None:
        _ = harness.run(harness.session.execute(PauseCommand()))

        assert _fail(harness, requested) is None

        output = harness.run(harness.session.report_finished())
        assert output.extend is not None

    @pytest.mark.parametrize('is_provider_empty', [True, False])
    def test_added_track_is_played(self, harness: SessionHarness, requested: Queue, is_provider_empty: bool) -> None:
        _ = harness.run(harness.session.report_finished())
        _ = _fail(harness, requested)
        if is_provider_empty:
            _ = harness.run(harness.session.extend_queue(requested, ()))
        assert harness.session.state.status.paused

        _ = harness.run(harness.session.execute(AddTracksCommand((QueueItem('n1'),))))

        assert harness.calls[-1] == ('load', 'n1', 0, False)
        assert not harness.session.state.status.paused

    def test_paused_player_stays_paused(self, harness: SessionHarness, requested: Queue) -> None:
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.extend_queue(requested, ()))
        _ = harness.run(harness.session.execute(PauseCommand()))
        harness.clear()

        _ = harness.run(harness.session.execute(AddTracksCommand((QueueItem('n1'),))))

        assert harness.session.state.status.paused
        assert harness.calls == []

    @pytest.mark.parametrize('position_ms', [180_000, 5000])
    def test_track_added_by_remote(self, harness: SessionHarness, requested: Queue, position_ms: int) -> None:
        _ = harness.run(harness.session.report_finished())
        _ = harness.run(harness.session.extend_queue(requested, ()))
        harness.advance(1000)
        queue = harness.echo().player_state.player_queue
        queue.playable_list.append(type(queue.playable_list[0])(playable_id='n1'))
        queue.version = foreign_version(7, harness.now_ms)
        status = make_playing_status(progress_ms=position_ms, paused=True)
        status.duration_ms = 180_000
        status.version = foreign_version(8, harness.now_ms)
        harness.clear()

        _ = harness.receive(own_state(queue=queue, status=status))

        is_continued = position_ms == 180_000
        assert (('load', 'n1', 0, False) in harness.calls) == is_continued
        assert harness.session.state.status.paused != is_continued

    def test_result_for_old_queue_is_dropped(self, harness: SessionHarness, requested: Queue) -> None:
        _ = harness.run(harness.session.execute(PlayQueueCommand(Queue.from_items([QueueItem('z')]))))

        assert not harness.session.needs_extension(requested)
        assert _fail(harness, requested) is None


class _Provider(FakeProvider):
    def __init__(self, results: List[Union[Exception, Sequence[QueueItem]]]) -> None:
        self.results = results
        self.count = 0

    @override
    def build(self, source: Source, options: StartOptions) -> Queue:
        items = [QueueItem('2', duration_ms=180_000), QueueItem('3', duration_ms=180_000)]
        queue = Queue.from_items(items, source=source)

        return Queue.from_items(items, source=source) if source.id == 'full' else _mark_replaced(queue)

    @override
    def extend(self, queue: Queue) -> Sequence[QueueItem]:
        self.count += 1
        result = self.results.pop(0) if len(self.results) > 0 else ()
        if isinstance(result, Exception):
            raise result

        return result


class _ProviderAsync(FakeProviderAsync):
    def __init__(self, provider: _Provider) -> None:
        self._provider = provider

    @override
    async def build(self, source: Source, options: StartOptions) -> Queue:
        return self._provider.build(source, options)

    @override
    async def extend(self, queue: Queue) -> Sequence[QueueItem]:
        return self._provider.extend(queue)


def _mark_replaced(queue: Queue) -> Queue:
    return replace(queue, is_start_replaced=True)


class TestPlayer:
    @pytest.fixture(autouse=True)
    def clock(self, monkeypatch: pytest.MonkeyPatch) -> FakeClock:
        result = FakeClock()
        monkeypatch.setattr(time, 'time', result)

        return result

    @pytest.fixture
    def server(self) -> Iterator[FakeYnisonServer]:
        shared = SharedState(make_state(active=False))
        shared.get_device(PLAYER_DEVICE_ID).capabilities.can_be_player = True
        fake = FakeYnisonServer()
        fake.default_state_script = shared.script
        yield fake
        fake.close()

    @pytest.fixture
    def handler(self) -> RecordingHandler:
        return RecordingHandler()

    @pytest.fixture
    def provider(self) -> _Provider:
        return _Provider([])

    @pytest.fixture
    def errors(self) -> List[YnisonError]:
        return []

    @pytest.fixture(params=['sync', 'async'])
    def driver(
        self,
        request: pytest.FixtureRequest,
        server: FakeYnisonServer,
        handler: RecordingHandler,
        provider: _Provider,
        errors: List[YnisonError],
    ) -> Iterator[Driver]:
        profile = DeviceProfile('Test Player', volume=0.5)
        driver: Driver

        if str(request.param) == 'sync':
            player = YnisonPlayer('fake', handler, profile, CLIENT_DEVICE_ID, queue_provider=provider)
            _ = server.patch_client(player)
            driver = SyncDriver(player)
        else:
            provider_async = _ProviderAsync(provider)
            player_async = YnisonPlayerAsync('fake', handler, profile, CLIENT_DEVICE_ID, queue_provider=provider_async)
            _ = server.patch_client(player_async)
            driver = AsyncDriver(player_async)

        _ = driver.client.on_error(errors.append)
        driver.start()
        wait_until(lambda: driver.client.playback_state.current_item is not None)
        yield driver
        driver.close()

    def test_network_error_is_retried(
        self, driver: Driver, handler: RecordingHandler, provider: _Provider, errors: List[YnisonError]
    ) -> None:
        provider.results = [NetworkError('fake'), (QueueItem('w1'),)]
        driver.call('play_queue', _make_wave())
        wait_until(lambda: len(errors) == 1)
        wait_until(lambda: any(call[:2] == ('load', 'w0') for call in handler.calls))
        wait_until(lambda: driver.client._session._loading is None)
        wait_until(lambda: provider.count == 2)

        driver.call('report_finished')
        wait_until(lambda: ('load', 'w1', 0, False) in handler.calls)

        assert isinstance(errors[0].__cause__, NetworkError)
        assert not driver.client.playback_state.status.paused

    def test_wrong_request_is_not_retried(self, driver: Driver, provider: _Provider, errors: List[YnisonError]) -> None:
        provider.results = [BadRequestError('fake')]
        driver.call('play_queue', _make_wave())
        wait_until(lambda: len(errors) == 1)
        wait_until(lambda: driver.client._session._extending is None)

        assert provider.count == 1

    def test_disconnect_stops_retries(self, driver: Driver, provider: _Provider, errors: List[YnisonError]) -> None:
        provider.results = [NetworkError('fake')]
        driver.call('play_queue', _make_wave())
        wait_until(lambda: len(errors) == 1)
        driver.call('disconnect')
        time.sleep(1.2)

        assert provider.count == 1

    @pytest.mark.parametrize(('source_id', 'position_ms'), [('full', 90_000), ('shifted', 0)])
    def test_replaced_track_starts_from_beginning(
        self, driver: Driver, handler: RecordingHandler, source_id: str, position_ms: int
    ) -> None:
        driver.call('start', Source.album(source_id), StartOptions(index=0, position_ms=90_000))
        wait_until(lambda: any(call[0] == 'load' for call in handler.calls))

        load = next(call for call in handler.calls if call[0] == 'load')
        assert load[1] == '2'
        assert isinstance(load[2], int)
        assert position_ms <= load[2] < position_ms + 5000
        assert not driver.client.playback_state.queue.is_start_replaced


class _GatedProvider(FakeProvider):
    """Продолжает волну по команде теста: сначала ошибка сети, затем новый трек."""

    def __init__(self) -> None:
        self.count = 0
        self.failure = threading.Event()
        self.success = threading.Event()

    @override
    def extend(self, queue: Queue) -> Sequence[QueueItem]:
        self.count += 1
        if self.count == 1:
            _ = self.failure.wait(60)

            raise NetworkError('fake')

        if self.count == 2:
            _ = self.success.wait(60)

            return (QueueItem('w1', batch_id='fake-batch', duration_ms=180_000),)

        return ()


class _GatedProviderAsync(FakeProviderAsync):
    def __init__(self, provider: _GatedProvider) -> None:
        self._provider = provider

    @override
    async def extend(self, queue: Queue) -> Sequence[QueueItem]:
        return await asyncio.get_running_loop().run_in_executor(None, self._provider.extend, queue)


class _RejectingServer(abc.ABC):
    """Сервер, который отвергает подключение активного плеера."""

    server: FakeYnisonServer
    protocol: ProtocolName

    def drop(self) -> None:
        self.reject()
        self.server._state_connections[-1].close()

    @abc.abstractmethod
    def reject(self) -> None:
        """Освобождает активность и включает отказ."""

    @property
    @abc.abstractmethod
    def active_device_id(self) -> Optional[str]:
        """Активное устройство."""

    @property
    @abc.abstractmethod
    def track_ids(self) -> List[str]:
        """Треки очереди на сервере."""

    @property
    @abc.abstractmethod
    def recommended_ids(self) -> List[str]:
        """Рекомендации волны на сервере."""

    @property
    @abc.abstractmethod
    def paused(self) -> bool:
        """Стоит ли воспроизведение на паузе."""

    @property
    @abc.abstractmethod
    def version(self) -> object:
        """Версия состояния, меняется с каждым принятым статусом."""


class _RejectingServerV1(_RejectingServer):
    protocol = 'v1'

    def __init__(self) -> None:
        self._shared = RejectingStateV1()
        self.server = FakeYnisonServer()
        self.server.default_state_script = self._shared.script

    @override
    def reject(self) -> None:
        with self._shared._send_lock:
            self._shared.rejects_connect = True
            self._shared.state.active_device_id_optional = ''
            self._shared.state.player_state = make_state().player_state
            self._shared.state.player_state.player_queue.version = foreign_version(777, 5)

    @property
    @override
    def active_device_id(self) -> Optional[str]:
        return self._shared.state.active_device_id_optional

    @property
    @override
    def track_ids(self) -> List[str]:
        return [item.playable_id for item in self._shared.state.player_state.player_queue.playable_list]

    @property
    @override
    def recommended_ids(self) -> List[str]:
        return self.track_ids[1:]

    @property
    @override
    def paused(self) -> bool:
        return self._shared.state.player_state.status.paused

    @property
    @override
    def version(self) -> object:
        return self._shared.state.player_state.status.version


class _RejectingServerV2(_RejectingServer):
    protocol = 'v2'

    def __init__(self) -> None:
        self._shared = RejectingState()
        self.server = FakeYnisonServerV2(self._shared.script)

    @override
    def reject(self) -> None:
        self._shared.rejects_active = True
        self._shared.state.active_device_id = None

    @property
    @override
    def active_device_id(self) -> Optional[str]:
        return self._shared.state.active_device_id

    @property
    @override
    def track_ids(self) -> List[str]:
        return self._shared.track_ids

    @property
    @override
    def recommended_ids(self) -> List[str]:
        wave = self._shared.queue.wave_entity
        playable = wave.next_recommended_playable if wave is not None else None

        return [playable.track.id] if playable is not None and playable.track is not None else []

    @property
    @override
    def paused(self) -> bool:
        return self._shared.status.paused

    @property
    @override
    def version(self) -> object:
        assert self._shared.state.player_state is not None

        return self._shared.state.player_state.version


class TestRejectedConnect:
    @pytest.fixture(autouse=True)
    def fast_reconnect(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def uniform(_a: float, _b: float) -> float:
            return 0.0

        monkeypatch.setattr(time, 'time', FakeClock())
        monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 10])
        monkeypatch.setattr(_base.random, 'uniform', uniform)

    @pytest.fixture(params=[_RejectingServerV1, _RejectingServerV2], ids=['v1', 'v2'])
    def remote(self, request: pytest.FixtureRequest) -> Iterator[_RejectingServer]:
        remote = _RejectingServerV1() if request.param is _RejectingServerV1 else _RejectingServerV2()
        yield remote
        remote.server.close()

    @pytest.fixture
    def handler(self) -> RecordingHandler:
        return RecordingHandler()

    @pytest.fixture
    def provider(self) -> Iterator[_GatedProvider]:
        provider = _GatedProvider()
        yield provider
        provider.failure.set()
        provider.success.set()

    @pytest.fixture(params=['sync', 'async'])
    def driver(
        self,
        request: pytest.FixtureRequest,
        remote: _RejectingServer,
        handler: RecordingHandler,
        provider: _GatedProvider,
    ) -> Iterator[Driver]:
        driver = make_protocol_player(str(request.param), remote.server, handler, remote.protocol)
        if isinstance(driver.client, YnisonPlayer):
            driver.client._queue_provider = provider
        elif isinstance(driver.client, YnisonPlayerAsync):
            driver.client._queue_provider = _GatedProviderAsync(provider)

        driver.start()
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        yield driver
        provider.failure.set()
        provider.success.set()
        driver.close()

    def starve(self, driver: Driver, handler: RecordingHandler, provider: _GatedProvider) -> None:
        driver.call('play_queue', _make_wave())
        wait_until(lambda: _get_loads(handler) == ['w0'])
        wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: driver.client._session._loading is None and provider.count == 1)
        driver.call('report_finished')
        provider.failure.set()
        wait_until(lambda: driver.client.playback_state.status.paused)
        wait_until(lambda: provider.count == 2)

    def pause(self, driver: Driver, remote: _RejectingServer) -> None:
        wait_until(lambda: remote.paused)
        version = remote.version
        driver.call('pause')
        wait_until(lambda: remote.version != version)

    def recover(self, driver: Driver, remote: _RejectingServer) -> None:
        errors: List[YnisonError] = []
        _ = driver.client.on_error(errors.append)
        count = len(remote.server._state_connections)
        wait_until(lambda: remote.paused)
        remote.drop()
        wait_until(lambda: len(remote.server._state_connections) == count + 2)
        wait_until(lambda: remote.active_device_id == CLIENT_DEVICE_ID and remote.track_ids == ['w0'])
        wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)

        assert sum(isinstance(error, YnisonServerError) for error in errors) == 1
        assert driver.client.playback_state.status.paused

    def settle(self, driver: Driver, handler: RecordingHandler) -> None:
        driver.call('seek', 5000)
        wait_until(lambda: ('seek', 5000) in handler.calls)

    def test_wave_continues_once(
        self, driver: Driver, remote: _RejectingServer, handler: RecordingHandler, provider: _GatedProvider
    ) -> None:
        self.starve(driver, handler, provider)
        self.recover(driver, remote)
        assert _get_loads(handler) == ['w0']

        provider.success.set()
        wait_until(lambda: _get_loads(handler) == ['w0', 'w1'])
        wait_until(lambda: remote.track_ids == ['w0', 'w1'] and not remote.paused)
        self.settle(driver, handler)

        assert [call for call in handler.calls if call[:2] == ('load', 'w1')] == [('load', 'w1', 0, False)]
        assert _get_loads(handler) == ['w0', 'w1']
        assert not driver.client.playback_state.status.paused
        assert not remote.paused

    @pytest.mark.parametrize('is_paused_before', [True, False])
    def test_paused_wave_does_not_continue(
        self,
        driver: Driver,
        remote: _RejectingServer,
        handler: RecordingHandler,
        provider: _GatedProvider,
        is_paused_before: bool,
    ) -> None:
        self.starve(driver, handler, provider)
        if is_paused_before:
            self.pause(driver, remote)
        self.recover(driver, remote)
        if not is_paused_before:
            driver.call('pause')

        provider.success.set()
        wait_until(lambda: remote.recommended_ids == ['w1'])
        self.settle(driver, handler)

        assert _get_loads(handler) == ['w0']
        assert ('play',) not in handler.calls
        assert driver.client.playback_state.status.paused
        assert remote.paused


def _get_loads(handler: RecordingHandler) -> List[object]:
    return [call[1] for call in handler.calls if call[0] == 'load']


@pytest.mark.parametrize(
    ('error', 'expected'),
    [
        (NetworkError('fake'), True),
        (TimedOutError(), True),
        (ConnectionResetError(), True),
        (BadRequestError('fake'), False),
        (YnisonError('fake'), False),
        (ValueError('fake'), False),
    ],
)
def test_connection_error(error: Exception, expected: bool) -> None:
    assert is_connection_error(error) == expected
