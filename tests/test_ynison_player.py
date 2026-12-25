import asyncio
import json
import threading
import urllib.parse
from typing import Awaitable, Iterator, List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from typing_extensions import override

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonConnectionClosedError,
    YnisonDeviceDisplacedError,
    YnisonError,
    YnisonUnauthorizedError,
    YnisonUnsupportedError,
)
from yandex_music.ynison import YnisonClient, YnisonPlayer, YnisonPlayerAsync, _base
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import (
    ConnectionState,
    ConnectionType,
    DeviceProfile,
    PlaybackDevice,
    PlaybackState,
    Queue,
    QueueItem,
    RepeatMode,
    Source,
    WaveSession,
)

from .ynison_drivers import Driver, make_player_driver, make_remote_driver
from .ynison_fake_server import (
    BAD_REQUEST_FRAME,
    CLIENT_DEVICE_ID,
    DISPLACED_FRAME,
    PLAYER_DEVICE_ID,
    UNAUTHORIZED_FRAME,
    FakeYnisonServer,
    SharedState,
    make_playing_status,
    make_queue,
    make_state,
    wait_until,
)
from .ynison_session_harness import RecordingHandler, foreign_version

REBALANCE_DETAILS = {'ynison-error-code': '300100001'}
REBALANCE_FRAME = json.dumps({'error': {'message': 'fake', 'details': REBALANCE_DETAILS}})


class BlockingHandler(RecordingHandler):
    """Плеер, у которого загрузку можно задержать или сломать."""

    def __init__(self) -> None:
        super().__init__()
        self.gate = threading.Event()
        self.gate.set()
        self.broken: Tuple[str, ...] = ()

    @override
    def load(self, item: QueueItem, position_ms: int, paused: bool) -> Optional[Awaitable[None]]:
        _ = super().load(item, position_ms, paused)
        _ = self.gate.wait(5)
        if item.id in self.broken:
            raise ValueError('fake')

        return None


class BlockingHandlerAsync(BlockingHandler):
    """То же с корутиной: ожидание не останавливает event loop."""

    @override
    async def load(self, item: QueueItem, position_ms: int, paused: bool) -> None:
        load = super().load
        _ = await asyncio.get_event_loop().run_in_executor(None, load, item, position_ms, paused)


@pytest.fixture(autouse=True)
def fast_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    def uniform(_a: float, _b: float) -> float:
        return 0

    monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 10])
    monkeypatch.setattr(_base.random, 'uniform', uniform)


@pytest.fixture(params=[True, False], ids=['status_version', 'no_status_version'])
def shared(request: pytest.FixtureRequest) -> SharedState:
    result = SharedState(make_state(status=make_playing_status(progress_ms=1000, paused=False)))
    result.keeps_status_version = request.param is True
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
def handler(kind: str) -> BlockingHandler:
    return BlockingHandler() if kind == 'sync' else BlockingHandlerAsync()


@pytest.fixture
def player(kind: str, server: FakeYnisonServer, handler: BlockingHandler) -> Iterator[Driver]:
    driver = make_player_driver(kind, server, handler)
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
    yield driver
    handler.gate.set()
    driver.close()


@pytest.fixture
def active(player: Driver, handler: BlockingHandler) -> Driver:
    player.call('activate')
    wait_until(lambda: len(handler.calls) == 1)
    assert handler.calls[0][:2] == ('load', '1000')
    wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: player.client._session._loading is None)
    handler.calls.clear()
    return player


@pytest.fixture
def remote(kind: str, server: FakeYnisonServer) -> Iterator[Driver]:
    driver = make_remote_driver(kind, server)
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
    yield driver
    driver.close()


def get_server_index(shared: SharedState) -> int:
    return shared.state.player_state.player_queue.current_playable_index


def drop_connection(server: FakeYnisonServer) -> None:
    server._state_connections[-1].close()


class TestPlayer:
    def test_device_info(self, player: Driver, server: FakeYnisonServer) -> None:
        header = urllib.parse.unquote(server.subprotocol_headers[0])
        device = server.requests[0].update_full_state.device
        own_device = player.client.playback_state.get_device(CLIENT_DEVICE_ID)

        assert own_device is not None
        assert own_device.title == 'Test Player'
        assert 'fake-app' in header
        assert device.info.title == 'Test Player'
        assert device.info.app_version == '1.2'
        assert device.capabilities.can_be_player
        assert device.volume_info.volume == 0.5

    def test_finish_plays_next(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        active.call('report_finished')
        wait_until(lambda: handler.calls == [('load', '1001', 0, False)])
        wait_until(lambda: get_server_index(shared) == 1)

    def test_failed_load_is_skipped(self, active: Driver, handler: BlockingHandler) -> None:
        errors: List[YnisonError] = []
        _ = active.client.on_error(errors.append)
        handler.broken = ('1001',)
        active.call('next_track')
        wait_until(lambda: ('load', '1002', 0, False) in handler.calls)
        wait_until(lambda: len(errors) == 1)

    def test_only_last_pending_load_is_called(self, active: Driver, handler: BlockingHandler) -> None:
        handler.gate.clear()
        active.call('play_index', 1)
        wait_until(lambda: len(handler.calls) == 1)
        active.call('play_index', 2)
        active.call('play_index', 0)
        handler.gate.set()
        wait_until(lambda: len(handler.calls) == 2)

        assert [call[1] for call in handler.calls] == ['1001', '1000']

    def test_lost_activity(
        self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        devices: List[Optional[PlaybackDevice]] = []
        _ = active.client.on_active_device(devices.append)
        shared.state.active_device_id_optional = PLAYER_DEVICE_ID
        shared.push(server)
        wait_until(lambda: handler.calls == [('stop',)])
        wait_until(lambda: len(devices) == 1)
        count = len(server.received)
        active.call('report_progress', 90000, 200000)
        active.call('report_finished')

        assert devices[0] is not None
        assert devices[0].id == PLAYER_DEVICE_ID
        assert len(server.received) == count

    def test_reconnect_keeps_playing(
        self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        drop_connection(server)
        active.call('next_track')
        server.wait_for(lambda: server.state_count == 2)
        wait_until(lambda: active.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: get_server_index(shared) == 1)
        requests = [item.update_full_state for item in server.requests if 'updateFullState' in item.to_dict()]

        assert requests[-1].is_currently_active
        wait_until(lambda: len(handler.calls) > 0)
        assert handler.calls == [('load', '1001', 0, False)]

    def test_activity_taken_during_disconnect(
        self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        shared.state.active_device_id_optional = PLAYER_DEVICE_ID
        drop_connection(server)
        wait_until(lambda: handler.calls == [('stop',)])
        wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)

    def test_race_with_remote(
        self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        errors: List[YnisonError] = []
        _ = active.client.on_error(errors.append)
        shared.is_muted = True
        active.call('next_track')
        server.wait_for(lambda: get_server_index(shared) == 1)
        queue = make_queue(2)
        queue.playable_list[0].playable_id = 'other'
        queue.version = foreign_version(77)
        with shared.edit(server) as state:
            state.player_state.player_queue = queue
        shared.is_muted = False

        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', 'other')])
        wait_until(lambda: len(errors) == 1)
        assert isinstance(errors[0], YnisonConflictError)

    def test_stale_frame(
        self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        shared.is_muted = True
        active.call('play_index', 1)
        server.wait_for(lambda: get_server_index(shared) == 1)
        stale = shared.state.to_json()
        active.call('play_index', 2)
        server.wait_for(lambda: get_server_index(shared) == 2)
        shared.is_muted = False
        server.push(stale)
        shared.push(server)
        active.call('report_volume', 0.9)
        server.wait_for(lambda: shared.get_device(CLIENT_DEVICE_ID).volume_info.volume > 0.8)

        assert active.client.playback_state.queue.current_index == 2
        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', '1002')])

    def test_volume_echo(
        self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer, shared: SharedState
    ) -> None:
        active.call('report_volume', 0.7)
        active.call('report_volume', 0.8)
        server.wait_for(lambda: sum('updateVolumeInfo' in item for item in server.received) == 2)
        volume = ynison_state.DeviceVolume(volume=0.2, version=foreign_version(5))
        shared.get_device(CLIENT_DEVICE_ID).volume_info = volume
        shared.push(server)
        wait_until(lambda: handler.calls == [('volume', 0.2)])

        assert sum('updateVolumeInfo' in item for item in server.received) == 2

    def test_pause_on_device(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        active.call('report_paused', 5000)
        wait_until(lambda: shared.state.player_state.status.paused)
        assert shared.state.player_state.status.progress_ms == 5000

        active.call('report_playing')
        wait_until(lambda: not shared.state.player_state.status.paused)
        assert handler.calls == []

    def test_track_info(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        item = QueueItem(id='1')
        active.call('play_queue', Queue.from_items((item,)))
        wait_until(lambda: len(handler.calls) == 1)
        active.call('report_track_info', item, 'Fake')

        wait_until(lambda: shared.state.player_state.player_queue.playable_list[0].title == 'Fake')
        assert len(handler.calls) == 1

    def test_own_volume(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        active.call('set_volume', 0.3)
        wait_until(lambda: handler.calls == [('volume', 0.3)])

        wait_until(lambda: abs(shared.get_device(CLIENT_DEVICE_ID).volume_info.volume - 0.3) < 0.001)

    def test_release(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        active.call('release')
        wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)
        wait_until(lambda: handler.calls[-1:] == [('stop',)])

        assert shared.state.player_state.status.paused

    def test_start_source(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        active.call('start', Source.album('77'))
        wait_until(lambda: handler.calls == [('load', '77-0', 0, False)])
        wait_until(lambda: shared.state.player_state.player_queue.entity_id == '77')

        with pytest.raises(ValueError, match='fake'):
            active.call('start', Source.album('broken'))

    def test_wave_is_extended(self, active: Driver, handler: BlockingHandler) -> None:
        wave = WaveSession('fake-session', ('fake:seed',))
        active.call('play_queue', Queue.from_items((QueueItem(id='w0'),), wave=wave))
        wait_until(lambda: len(handler.calls) == 1)

        for index in range(1, 4):
            wait_until(lambda: active.client._session._loading is None)
            active.call('report_finished')
            expected = ('load', f'wave-{index}', 0, False)
            wait_until(lambda expected=expected: handler.calls[-1:] == [expected])

    def test_failed_extension_ends_wave(self, active: Driver, handler: BlockingHandler, shared: SharedState) -> None:
        errors: List[YnisonError] = []
        _ = active.client.on_error(errors.append)
        active.call('play_queue', Queue.from_items((QueueItem(id='w0'),), wave=WaveSession('broken', ('fake:seed',))))
        wait_until(lambda: len(errors) == 1)
        wait_until(lambda: active.client._session._loading is None)
        active.call('report_finished')

        wait_until(lambda: shared.state.player_state.status.paused)
        wait_until(lambda: len(errors) == 2)
        assert [type(error.__cause__) for error in errors] == [ValueError, ValueError]
        assert [call[0] for call in handler.calls] == ['load']

    def test_displaced(self, active: Driver, handler: BlockingHandler, server: FakeYnisonServer) -> None:
        server.push(DISPLACED_FRAME)

        assert isinstance(active.join(), YnisonDeviceDisplacedError)
        assert handler.calls == [('stop',)]
        assert active.client.connection_state is ConnectionState.DISCONNECTED

    def test_disconnect_stops_sound(self, active: Driver, handler: BlockingHandler) -> None:
        active.call('disconnect')

        assert active.join() is None
        assert handler.calls == [('stop',)]


class TestConstruction:
    def test_async_handler_is_rejected(self) -> None:
        class AsyncHandler(RecordingHandler):
            @override
            async def load(self, item: QueueItem, position_ms: int, paused: bool) -> None: ...

        with pytest.raises(TypeError):
            _ = YnisonPlayer('fake-token', AsyncHandler(), DeviceProfile('Fake'))

    def test_device_id_differs_from_remote(self) -> None:
        player = YnisonPlayer('fake-token', RecordingHandler(), DeviceProfile('Fake'))
        player_async = YnisonPlayerAsync('fake-token', RecordingHandler(), DeviceProfile('Fake'))

        assert player._device_id == player_async._device_id
        assert player._device_id != YnisonClient('fake-token')._device_id

    def test_unsupported_connection_type(self) -> None:
        profile = DeviceProfile('Fake', connection_type=ConnectionType.SPECTATOR)

        with pytest.raises(YnisonUnsupportedError):
            _ = YnisonPlayer('fake-token', RecordingHandler(), profile)

    def test_command_without_connection(self) -> None:
        player = YnisonPlayer('fake-token', RecordingHandler(), DeviceProfile('Fake'))

        with pytest.raises(YnisonConnectionClosedError):
            player.next_track()


class TestRemote:
    def test_new_commands(self, remote: Driver, shared: SharedState, server: FakeYnisonServer) -> None:
        remote.call('seek', 42000)
        server.wait_for(lambda: shared.state.player_state.status.progress_ms == 42000)
        remote.call('pause')
        server.wait_for(lambda: shared.state.player_state.status.paused)
        remote.call('play')
        server.wait_for(lambda: not shared.state.player_state.status.paused)
        remote.call('set_speed', 1.5)
        server.wait_for(lambda: shared.state.player_state.status.playback_speed == 1.5)
        remote.call('add_tracks', [QueueItem(id='new')], 1)
        server.wait_for(lambda: len(shared.state.player_state.player_queue.playable_list) == 4)
        remote.call('move_item', 1, 3)
        remote.call('remove_items', [0])
        remote.call('set_repeat', RepeatMode.ALL)
        remote.call('set_shuffle', True)
        server.wait_for(lambda: len(shared.state.player_state.player_queue.shuffle_optional.playable_indices) == 3)
        assert [item.playable_id for item in shared.state.player_state.player_queue.playable_list] == [
            '1001',
            '1002',
            'new',
        ]

        remote.call('transfer_to', PLAYER_DEVICE_ID)
        remote.call('set_volume', 0.3)
        server.wait_for(lambda: shared.get_device(PLAYER_DEVICE_ID).volume_info.volume > 0.29)

    def test_events(self, remote: Driver, shared: SharedState, server: FakeYnisonServer) -> None:
        states: List[PlaybackState] = []
        connections: List[ConnectionState] = []
        _ = remote.client.on_playback(states.append)
        _ = remote.client.on_connection(connections.append)
        remote.call('next_track')
        wait_until(lambda: len(states) == 1)
        server.wait_for(lambda: get_server_index(shared) == 1)
        shared.push(server)
        drop_connection(server)
        wait_until(lambda: connections == [ConnectionState.CONNECTING, ConnectionState.PASSIVE])

        assert states[0].queue.current_index == 1
        assert len(states) == 1

    def test_rejected_edit(self, remote: Driver, shared: SharedState, server: FakeYnisonServer) -> None:
        errors: List[YnisonError] = []
        _ = remote.client.on_error(errors.append)
        before = shared.state.to_json()
        shared.is_muted = True
        remote.call('remove_items', [1])
        server.wait_for(lambda: 'updatePlayerState' in server.received[-1])
        server.push(BAD_REQUEST_FRAME)
        server.push(before)
        wait_until(lambda: len(remote.client.playback_state.queue.items) == 3)

        assert len(errors) == 1

    def test_rebalance(self, remote: Driver, server: FakeYnisonServer) -> None:
        server.push(REBALANCE_FRAME)
        server.wait_for(lambda: server.state_count == 2)

        assert server.redirect_count == 2
        wait_until(lambda: remote.client.connection_state is ConnectionState.PASSIVE)

    def test_command_during_rebalance(self, remote: Driver, shared: SharedState, server: FakeYnisonServer) -> None:
        states: List[ConnectionState] = []
        _ = remote.client.on_connection(states.append)
        server.push(json.dumps({'error': {'details': {**REBALANCE_DETAILS, 'ynison-backoff-millis': '300'}}}))
        wait_until(lambda: ConnectionState.CONNECTING in states)
        remote.call('next_track')

        server.wait_for(lambda: get_server_index(shared) == 1)
        assert server.state_count == 2


class TestUpdateToken:
    def test_new_token_is_used_after_reconnect(self, remote: Driver, server: FakeYnisonServer) -> None:
        remote.client.update_token('new-fake-token')
        server.push(UNAUTHORIZED_FRAME)
        server.wait_for(lambda: server.state_count == 2)

        assert remote.client._get_headers()['Authorization'] == 'OAuth new-fake-token'
        assert remote.client._device_id == CLIENT_DEVICE_ID

    def test_same_token_is_terminal(self, remote: Driver, server: FakeYnisonServer) -> None:
        server.push(UNAUTHORIZED_FRAME)

        assert isinstance(remote.join(), YnisonUnauthorizedError)
