import asyncio
import json
import time
import urllib.parse
from typing import Callable, Dict, Iterator, List, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonConnectionClosedError,
    YnisonError,
    YnisonNoActiveDeviceError,
    YnisonProtocolError,
    YnisonServerError,
    YnisonUnsupportedError,
)
from yandex_music.ynison import YnisonClient, YnisonClientAsync, _base
from yandex_music.ynison._protocol.fallback import parse_fallback
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import (
    ConnectionState,
    ConnectionType,
    PlaybackDevice,
    PlaybackState,
    Queue,
    QueueItem,
    RepeatMode,
    Source,
)

from .ynison_backends import (
    Backend,
    V1Backend,
    V2Backend,
    make_protocol_player,
    make_protocol_remote,
    make_shared_v1,
    make_shared_v2,
)
from .ynison_drivers import Driver
from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, SharedState, wait_until
from .ynison_fake_server_v2 import (
    UNSUPPORTED_PROTOCOL_FRAME,
    FakeYnisonServerV2,
    RejectedRequestError,
    SharedStateV2,
    make_fallback_frame,
)
from .ynison_session_harness import RecordingHandler

PROTOCOLS: Dict[str, ProtocolName] = {'v1': 'v1', 'v2': 'v2', 'auto': 'auto'}


@pytest.fixture(autouse=True)
def fast_backoff(monkeypatch: pytest.MonkeyPatch) -> None:
    def uniform(_a: float, _b: float) -> float:
        return 0

    monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 10])
    monkeypatch.setattr(_base.random, 'uniform', uniform)


@pytest.fixture
def shared_v1() -> SharedState:
    return make_shared_v1()


@pytest.fixture
def shared_v2() -> SharedStateV2:
    return make_shared_v2()


@pytest.fixture
def server(shared_v1: SharedState, shared_v2: SharedStateV2) -> Iterator[FakeYnisonServerV2]:
    fake = FakeYnisonServerV2(shared_v2.script)
    fake.default_state_script = shared_v1.script
    yield fake
    fake.close()


@pytest.fixture(params=['sync', 'async'])
def kind(request: pytest.FixtureRequest) -> str:
    return str(request.param)


@pytest.fixture(params=list(PROTOCOLS))
def protocol(request: pytest.FixtureRequest) -> ProtocolName:
    return PROTOCOLS[str(request.param)]


@pytest.fixture
def backend(
    protocol: ProtocolName, server: FakeYnisonServerV2, shared_v1: SharedState, shared_v2: SharedStateV2
) -> Backend:
    return V1Backend(server, shared_v1) if protocol == 'v1' else V2Backend(server, shared_v2)


@pytest.fixture
def backend_v1(server: FakeYnisonServerV2, shared_v1: SharedState) -> V1Backend:
    return V1Backend(server, shared_v1)


@pytest.fixture
def handler() -> RecordingHandler:
    return RecordingHandler()


@pytest.fixture
def drivers() -> Iterator[List[Driver]]:
    started: List[Driver] = []
    yield started
    for driver in started:
        driver.close()


def start(drivers: List[Driver], driver: Driver, state: ConnectionState = ConnectionState.PASSIVE) -> Driver:
    drivers.append(driver)
    driver.start()
    wait_until(lambda: driver.client.connection_state is state)
    return driver


@pytest.fixture
def remote(kind: str, server: FakeYnisonServerV2, protocol: ProtocolName, drivers: List[Driver]) -> Driver:
    return start(drivers, make_protocol_remote(kind, server, protocol))


@pytest.fixture
def player(
    kind: str, server: FakeYnisonServerV2, protocol: ProtocolName, handler: RecordingHandler, drivers: List[Driver]
) -> Driver:
    return start(drivers, make_protocol_player(kind, server, handler, protocol))


def take_activity(driver: Driver, handler: RecordingHandler) -> None:
    driver.call('activate')
    wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: len(handler.calls) == 1)
    assert handler.calls[0][:2] == ('load', '1000')
    handler.calls.clear()


@pytest.fixture
def active(player: Driver, handler: RecordingHandler) -> Driver:
    take_activity(player, handler)
    return player


def drop_connection(server: FakeYnisonServerV2) -> None:
    server._state_connections[-1].close()


def collect_errors(driver: Driver) -> List[YnisonError]:
    errors: List[YnisonError] = []
    _ = driver.client.on_error(errors.append)
    return errors


def get_confirmed_index(driver: Driver) -> int:
    state = driver.client.latest_state
    if state is None:
        return driver.client.playback_state.queue.current_index

    return state.player_state.player_queue.current_playable_index


class TestRemote:
    def test_queue_and_devices_listeners(self, remote: Driver) -> None:
        queues: List[Queue] = []
        devices: List[Tuple[PlaybackDevice, ...]] = []
        queue_listener = queues.append
        devices_listener = devices.append

        assert remote.client.on_queue(queue_listener) is queue_listener
        assert remote.client.on_devices(devices_listener) is devices_listener

        remote.call('next_track')
        wait_until(lambda: len(queues) > 0 and queues[-1].current_index == 1)
        remote.call('set_volume', 0.25, PLAYER_DEVICE_ID)
        wait_until(lambda: len(devices) > 0)

        volumes = {device.id: device.volume for device in devices[-1]}
        assert volumes[PLAYER_DEVICE_ID] == pytest.approx(0.25)

    def test_playback(self, remote: Driver, backend: Backend) -> None:
        remote.call('seek', 42000)
        wait_until(lambda: backend.position_ms == 42000)
        remote.call('pause')
        wait_until(lambda: backend.paused)
        remote.call('play')
        wait_until(lambda: not backend.paused)
        remote.call('set_speed', 1.5)
        wait_until(lambda: backend.speed == 1.5)
        remote.call('next_track')
        wait_until(lambda: backend.index == 1)
        wait_until(lambda: get_confirmed_index(remote) == 1)
        remote.call('previous_track')
        wait_until(lambda: backend.index == 0)
        remote.call('play_index', 2)
        wait_until(lambda: backend.index == 2)
        wait_until(lambda: remote.client.playback_state.queue.current_index == 2)

    @pytest.mark.parametrize('waits_for_answer', [True, False])
    @pytest.mark.parametrize('switch', ['next_track', 'previous_track'])
    def test_pause_right_after_switch(
        self, remote: Driver, backend: Backend, server: FakeYnisonServerV2, switch: str, waits_for_answer: bool
    ) -> None:
        errors = collect_errors(remote)
        remote.call('next_track')
        wait_until(lambda: get_confirmed_index(remote) == 1)
        index = 2 if switch == 'next_track' else 0
        remote.call(switch)
        if waits_for_answer:
            wait_until(lambda: get_confirmed_index(remote) == index)
            time.sleep(0.02)
        remote.call('pause')
        wait_until(lambda: backend.paused)
        remote.call('resume')
        wait_until(lambda: not backend.paused)

        assert backend.index == index
        assert errors == []
        assert server.state_count + server.v2_count == 1

    def test_queue(self, remote: Driver, backend: Backend) -> None:
        remote.call('add_tracks', [QueueItem(id='new')], 1)
        wait_until(lambda: backend.track_ids == ['1000', 'new', '1001', '1002'])
        remote.call('move_item', 1, 3)
        wait_until(lambda: backend.track_ids == ['1000', '1001', '1002', 'new'])
        remote.call('remove_items', [1, 2])
        wait_until(lambda: backend.track_ids == ['1000', 'new'])
        remote.call('set_repeat', RepeatMode.ALL)
        wait_until(lambda: backend.repeats_all)
        remote.call('set_shuffle', True)
        wait_until(lambda: sorted(backend.order) == [0, 1])
        wait_until(lambda: remote.client.playback_state.queue.is_shuffled)
        queue = remote.client.playback_state.queue

        assert [item.id for item in queue.items] == ['1000', 'new']
        assert queue.repeat_mode is RepeatMode.ALL
        remote.call('set_shuffle', False)
        wait_until(lambda: backend.order == [])

    def test_devices(self, remote: Driver, backend: Backend) -> None:
        device = remote.client.playback_state.active_device
        assert device is not None
        assert device.id == PLAYER_DEVICE_ID

        remote.call('transfer_to', PLAYER_DEVICE_ID)
        remote.call('set_volume', 0.3)
        wait_until(lambda: abs(backend.get_volume(PLAYER_DEVICE_ID) - 0.3) < 0.001)
        backend.set_active(None)
        wait_until(lambda: remote.client.playback_state.active_device_id is None)

        with pytest.raises(YnisonNoActiveDeviceError):
            remote.call('pause')

    def test_expected_queue_survives_track_change(self, remote: Driver, backend: Backend) -> None:
        queue = remote.client.playback_state.queue
        remote.call('next_track')
        wait_until(lambda: remote.client.playback_state.queue.current_index == 1)
        remote.call('play_index', 2, queue)

        wait_until(lambda: backend.index == 2)

    def test_events(self, remote: Driver) -> None:
        states: List[PlaybackState] = []
        _ = remote.client.on_playback(states.append)
        remote.call('next_track')
        wait_until(lambda: any(state.queue.current_index == 1 for state in states))

        assert states[-1].current_item is not None
        assert states[-1].current_item.id == '1001'

    def test_reconnect(self, remote: Driver, server: FakeYnisonServerV2, protocol: ProtocolName) -> None:
        drop_connection(server)
        server.wait_for(lambda: server.redirect_count == 2)
        wait_until(lambda: remote.client.connection_state is ConnectionState.PASSIVE)

        assert (server.state_count, server.v2_count) == ((2, 0) if protocol == 'v1' else (0, 2))


class TestSessionContext:
    def test_sync(self, server: FakeYnisonServerV2, protocol: ProtocolName) -> None:
        client = server.patch_client(YnisonClient('fake-token', CLIENT_DEVICE_ID, protocol=protocol))

        with client.session(timeout=5) as opened:
            assert len(opened.playback_state.queue.items) == 3

    def test_async(self, server: FakeYnisonServerV2, protocol: ProtocolName) -> None:
        client = server.patch_client(YnisonClientAsync('fake-token', CLIENT_DEVICE_ID, protocol=protocol))

        async def run() -> int:
            async with client.session(timeout=5) as opened:
                return len(opened.playback_state.queue.items)

        assert asyncio.run(run()) == 3


class TestPlayer:
    def test_own_actions_are_reported(self, active: Driver, handler: RecordingHandler, backend: Backend) -> None:
        assert backend.active_device_id == CLIENT_DEVICE_ID

        active.call('report_finished')
        wait_until(lambda: handler.calls == [('load', '1001', 0, False)])
        wait_until(lambda: backend.index == 1)
        active.call('pause')
        wait_until(lambda: backend.paused)
        active.call('report_progress', 0, 200_000)
        active.call('report_playing', 5000)
        wait_until(lambda: not backend.paused and backend.position_ms >= 5000)
        active.call('set_repeat', RepeatMode.ALL)
        wait_until(lambda: backend.repeats_all)
        active.call('add_tracks', [QueueItem(id='new')])
        wait_until(lambda: backend.track_ids[-1:] == ['new'])

    @pytest.mark.usefixtures('active')
    def test_remote_actions(self, handler: RecordingHandler, backend: Backend) -> None:
        backend.press_next()
        wait_until(lambda: len(handler.calls) == 1)
        assert handler.calls[0][:2] == ('load', '1001')

        backend.set_client_volume(0.2)
        wait_until(lambda: handler.calls[-1:] == [('volume', 0.2)])

    def test_lost_activity(self, active: Driver, handler: RecordingHandler, backend: Backend) -> None:
        backend.set_active(PLAYER_DEVICE_ID)
        wait_until(lambda: handler.calls == [('stop',)])

        assert active.client.connection_state is ConnectionState.PASSIVE

    def test_reconnect_keeps_playing(
        self, active: Driver, handler: RecordingHandler, server: FakeYnisonServerV2, backend: Backend
    ) -> None:
        drop_connection(server)
        active.call('next_track')
        server.wait_for(lambda: server.redirect_count == 2)
        wait_until(lambda: active.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: backend.index == 1)
        wait_until(lambda: handler.calls == [('load', '1001', 0, False)])

    def test_activity_taken_during_disconnect(
        self, active: Driver, handler: RecordingHandler, server: FakeYnisonServerV2, backend: Backend
    ) -> None:
        backend.set_active(PLAYER_DEVICE_ID, notify=False)
        drop_connection(server)
        wait_until(lambda: handler.calls == [('stop',)])
        wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)

    def test_release(self, active: Driver, handler: RecordingHandler, backend: Backend) -> None:
        active.call('release')
        wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)
        wait_until(lambda: handler.calls[-1:] == [('stop',)])

        assert backend.active_device_id is None
        assert backend.paused

    @pytest.mark.parametrize('waits_for_answer', [False, True])
    def test_play_queue_right_after_release(
        self, active: Driver, handler: RecordingHandler, backend: Backend, waits_for_answer: bool
    ) -> None:
        errors = collect_errors(active)
        for name in ('a', 'b'):
            active.call('release')
            if waits_for_answer:
                wait_until(lambda: active.client.connection_state is ConnectionState.PASSIVE)
            active.call('play_queue', Queue.from_items((QueueItem(id=name),)))
            if waits_for_answer:
                wait_until(lambda: active.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: backend.track_ids == ['b'] and not backend.paused)
        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', 'b')])
        time.sleep(0.05)

        assert active.client.connection_state is ConnectionState.ACTIVE
        assert backend.active_device_id == CLIENT_DEVICE_ID
        assert not active.client.playback_state.status.paused
        assert handler.calls[-1][3] is False
        assert errors == []

    def test_start_source_right_after_release(
        self, active: Driver, handler: RecordingHandler, backend: Backend
    ) -> None:
        active.call('release')
        active.call('start', Source.album('77'))
        wait_until(lambda: backend.track_ids == ['77-0', '77-1'] and not backend.paused)
        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', '77-0')])
        time.sleep(0.05)

        assert active.client.connection_state is ConnectionState.ACTIVE
        assert backend.active_device_id == CLIENT_DEVICE_ID

    def test_start_source(self, active: Driver, handler: RecordingHandler, backend: Backend) -> None:
        active.call('start', Source.album('77'))
        wait_until(lambda: handler.calls == [('load', '77-0', 0, False)])
        wait_until(lambda: backend.track_ids == ['77-0', '77-1'])

    def test_play_queue_without_active_device(
        self, player: Driver, handler: RecordingHandler, backend: Backend
    ) -> None:
        backend.set_active(None)
        wait_until(lambda: player.client.playback_state.active_device_id is None)
        player.call('play_queue', Queue.from_items((QueueItem(id='a'), QueueItem(id='b')), current_index=1))
        wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: len(handler.calls) == 1)

        assert handler.calls[0][:2] == ('load', 'b')
        assert backend.active_device_id == CLIENT_DEVICE_ID
        wait_until(lambda: backend.track_ids == ['a', 'b'])

    def test_disconnect(self, active: Driver, handler: RecordingHandler) -> None:
        active.call('disconnect')

        assert active.join() is None
        assert handler.calls == [('stop',)]


class TestV2:
    def test_start_is_forwarded(
        self, kind: str, server: FakeYnisonServerV2, shared_v2: SharedStateV2, drivers: List[Driver]
    ) -> None:
        driver = start(drivers, make_protocol_remote(kind, server, 'v2'))
        driver.call('start', Source.album('77'))
        wait_until(lambda: shared_v2.track_ids == ['77-0'])

        assert server.wait_v2_request('player_command').player_command is not None

    def test_unavailable_v1_features(self, kind: str, server: FakeYnisonServerV2, drivers: List[Driver]) -> None:
        driver = start(drivers, make_protocol_remote(kind, server, 'v2'))
        queue = Queue.from_items((QueueItem(id='1'),))

        with pytest.raises(YnisonUnsupportedError):
            driver.call('play_queue', queue)
        with pytest.raises(YnisonUnsupportedError):
            driver.call('send', ynison_state.PutYnisonStateRequest())
        with pytest.raises(YnisonUnsupportedError):
            _ = driver.client.state

        assert driver.client.latest_state is None

    def test_spectator(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        shared_v2: SharedStateV2,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        driver = start(drivers, make_protocol_player(kind, server, handler, 'v2', ConnectionType.SPECTATOR))
        driver.call('next_track')
        wait_until(lambda: shared_v2.queue.current_playable_index == 1)

        assert driver.client.playback_state.get_device(CLIENT_DEVICE_ID) is None
        with pytest.raises(YnisonUnsupportedError):
            driver.call('activate')

        V2Backend(server, shared_v2).set_active(None)
        wait_until(lambda: driver.client.playback_state.active_device_id is None)
        with pytest.raises(YnisonUnsupportedError):
            driver.call('play_queue', Queue.from_items((QueueItem(id='1'),)))

    def test_private_group(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        driver = start(
            drivers,
            make_protocol_player(kind, server, handler, 'v2', ConnectionType.PRIVATE_GROUP),
            ConnectionState.ACTIVE,
        )
        driver.call('play_queue', Queue.from_items((QueueItem(id='1'),)))
        wait_until(lambda: handler.calls[-1:] == [('load', '1', 0, False)])
        server.wait_for(lambda: len(server.v2_requests) > 1)

        assert [device.id for device in driver.client.playback_state.devices] == [CLIENT_DEVICE_ID]

    def test_command_revision(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        shared_v2: SharedStateV2,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        driver = start(drivers, make_protocol_player(kind, server, handler, 'v2'))
        take_activity(driver, handler)
        errors = collect_errors(driver)
        driver.call('pause')
        wait_until(lambda: shared_v2.status.paused)
        revision = get_revision(shared_v2)
        driver.call('play')
        wait_until(lambda: not shared_v2.status.paused)
        shared_v2.forward(server, v2.PlayerCommand(play_item=v2.PlayItemCommand(index=2), expected_revision=revision))
        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', '1002')])
        assert errors == []

        driver.call('remove_items', [0])
        shared_v2.forward(server, v2.PlayerCommand(play_item=v2.PlayItemCommand(index=0), expected_revision=revision))
        wait_until(lambda: len(errors) == 1)

        assert isinstance(errors[0], YnisonConflictError)
        assert handler.calls[-1][:2] == ('load', '1002')

    def test_command_indices_belong_to_window(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        shared_v2: SharedStateV2,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        driver = start(drivers, make_protocol_player(kind, server, handler, 'v2'))
        take_activity(driver, handler)
        errors = collect_errors(driver)
        ids = [str(index) for index in range(210)]
        driver.call('play_queue', Queue.from_items(tuple(QueueItem(id=item) for item in ids), current_index=150))
        wait_until(lambda: len(shared_v2.track_ids) > 100 and handler.calls[-1:] == [('load', '150', 0, False)])
        window = list(shared_v2.track_ids)
        assert window[0] != ids[0]

        command = v2.PlayerCommand(play_item=v2.PlayItemCommand(index=20), expected_revision=get_revision(shared_v2))
        shared_v2.forward(server, command)
        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', window[20])])
        wait_until(lambda: shared_v2.track_ids[shared_v2.queue.current_playable_index] == window[20])

        removed = shared_v2.track_ids[-1]
        command = v2.PlayerCommand(
            remove_from_queue=v2.RemovePlayableFromQueueCommand(indices=[len(shared_v2.track_ids) - 1]),
            expected_revision=get_revision(shared_v2),
        )
        shared_v2.forward(server, command)
        wait_until(lambda: len(driver.client.playback_state.queue.items) == len(ids) - 1)

        assert [item.id for item in driver.client.playback_state.queue.items] == [i for i in ids if i != removed]
        assert errors == []


def get_revision(shared: SharedStateV2) -> str:
    assert shared.state.player_state is not None
    assert shared.state.player_state.version is not None
    return shared.state.player_state.version.revision


class TestFallback:
    @pytest.fixture
    def remote(self, kind: str, server: FakeYnisonServerV2, drivers: List[Driver]) -> Driver:
        return start(drivers, make_protocol_remote(kind, server, 'auto'))

    def test_on_connect(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        shared_v2: SharedStateV2,
        backend_v1: V1Backend,
        drivers: List[Driver],
    ) -> None:
        shared_v2.rejected = ('connect_command',)
        driver = make_protocol_remote(kind, server, 'auto')
        errors = collect_errors(driver)
        _ = start(drivers, driver)
        driver.call('next_track')
        wait_until(lambda: backend_v1.index == 1)

        assert (server.v2_count, server.state_count) == (1, 1)
        assert errors == []
        assert driver.client.latest_state is not None

    @pytest.mark.parametrize(
        ('name', 'args'),
        [
            ('seek', (42000,)),
            ('play_index', (2,)),
            ('set_volume', (0.3,)),
            ('transfer_to', (PLAYER_DEVICE_ID,)),
            ('start', (Source.album('77'),)),
        ],
        ids=lambda value: value if isinstance(value, str) else '',
    )
    def test_rejected_command_is_repeated(
        self,
        remote: Driver,
        server: FakeYnisonServerV2,
        shared_v2: SharedStateV2,
        backend_v1: V1Backend,
        name: str,
        args: Tuple[object, ...],
    ) -> None:
        errors = collect_errors(remote)
        shared_v2.rejected = ('player_command', 'volume_command', 'active_device_command')
        remote.call(name, *args)

        checks = {
            'seek': lambda: backend_v1.position_ms == 42000,
            'play_index': lambda: backend_v1.index == 2,
            'set_volume': lambda: abs(backend_v1.get_volume(PLAYER_DEVICE_ID) - 0.3) < 0.001,
            'transfer_to': lambda: any('updateActiveDevice' in item for item in server.received),
            'start': lambda: backend_v1.track_ids == ['77-0', '77-1'],
        }
        wait_until(checks[name])
        wait_until(lambda: len(server.received) == 2)
        assert errors == []

    def test_index_command_is_not_repeated_for_another_queue(
        self, remote: Driver, shared_v1: SharedState, shared_v2: SharedStateV2
    ) -> None:
        errors = collect_errors(remote)
        shared_v1.state.player_state.player_queue.playable_list[0].playable_id = 'other'
        shared_v2.rejected = ('player_command',)
        remote.call('play_index', 2)
        wait_until(lambda: len(errors) == 1)

        assert isinstance(errors[0], YnisonConflictError)
        assert shared_v1.state.player_state.player_queue.current_playable_index == 0

    def test_without_rejected_command(self, remote: Driver, server: FakeYnisonServerV2, backend_v1: V1Backend) -> None:
        remote.call('seek', 42000)
        server.push(UNSUPPORTED_PROTOCOL_FRAME)
        server.wait_for(lambda: server.state_count == 1)
        wait_until(lambda: remote.client.connection_state is ConnectionState.PASSIVE)
        remote.call('pause')
        wait_until(lambda: backend_v1.paused)

        assert backend_v1.position_ms != 42000

    def test_rejected_takeover_is_repeated(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        shared_v1: SharedState,
        shared_v2: SharedStateV2,
        backend_v1: V1Backend,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        shared_v1.state.active_device_id_optional = ''
        shared_v2.state.active_device_id = None
        shared_v2.rejected = ('active_device_command',)
        driver = start(drivers, make_protocol_player(kind, server, handler, 'auto'))
        errors = collect_errors(driver)
        driver.call('play_queue', Queue.from_items((QueueItem(id='a'), QueueItem(id='b'))))
        wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: backend_v1.track_ids == ['a', 'b'])
        wait_until(lambda: [call[:2] for call in handler.calls] == [('load', 'a')])

        driver.call('pause')
        wait_until(lambda: backend_v1.paused)
        states = [request.update_player_state.player_state.player_queue for request in server.requests]
        starts = [queue for queue in states if len(queue.playable_list) > 0]

        assert errors == []
        assert [call[:2] for call in handler.calls].count(('load', 'a')) == 1
        assert len(starts) == 1
        assert sum(request.active_device_command is not None for request in server.v2_requests) == 1

    def test_active_player_keeps_playing(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        backend_v1: V1Backend,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        driver = start(drivers, make_protocol_player(kind, server, handler, 'auto'))
        take_activity(driver, handler)
        driver.call('next_track')
        backend_v1.set_active(None, notify=False)
        server.push(UNSUPPORTED_PROTOCOL_FRAME)
        server.wait_for(lambda: server.state_count == 1)
        wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)

        assert backend_v1.active_device_id == CLIENT_DEVICE_ID
        assert backend_v1.index == 1
        driver.call('next_track')
        wait_until(lambda: backend_v1.index == 2)
        wait_until(lambda: [call[:2] for call in handler.calls] == [('load', '1001'), ('load', '1002')])

    def test_v2_is_not_restored_until_new_connect(
        self, kind: str, server: FakeYnisonServerV2, drivers: List[Driver]
    ) -> None:
        driver = start(drivers, make_protocol_remote(kind, server, 'auto'))
        server.push(UNSUPPORTED_PROTOCOL_FRAME)
        server.wait_for(lambda: server.state_count == 1)
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        drop_connection(server)
        server.wait_for(lambda: server.state_count == 2)
        assert server.v2_count == 1

        assert driver.client._protocol.is_v2 is False
        driver.client._reset_connection_state()
        assert driver.client._protocol.is_v2

    def test_network_error_keeps_v2(self, remote: Driver, server: FakeYnisonServerV2) -> None:
        errors = collect_errors(remote)
        drop_connection(server)
        server.wait_for(lambda: server.v2_count == 2)
        wait_until(lambda: len(errors) == 1)

        assert isinstance(errors[0], YnisonConnectionClosedError)
        assert server.state_count == 0

    @pytest.mark.parametrize(
        'frame',
        [
            make_fallback_frame('fake-rid', reason='OTHER'),
            make_fallback_frame('fake-rid', command_applied='true'),
            make_fallback_frame(''),
        ],
        ids=['reason', 'applied', 'rid'],
    )
    def test_other_precondition_error(self, remote: Driver, server: FakeYnisonServerV2, frame: str) -> None:
        errors = collect_errors(remote)
        server.push(frame)
        wait_until(lambda: len(errors) == 1)

        assert isinstance(errors[0], YnisonServerError)
        assert (server.v2_count, server.state_count) == (1, 0)

    @pytest.mark.parametrize('frame', [UNSUPPORTED_PROTOCOL_FRAME, make_fallback_frame('fake-rid')])
    def test_explicit_v2_fails(self, kind: str, server: FakeYnisonServerV2, drivers: List[Driver], frame: str) -> None:
        driver = start(drivers, make_protocol_remote(kind, server, 'v2'))
        server.push(frame)
        error = driver.join()

        assert isinstance(error, YnisonProtocolError)
        assert isinstance(error.__cause__, YnisonServerError)
        assert server.state_count == 0

    def test_v1_client_treats_it_as_server_error(
        self, kind: str, server: FakeYnisonServerV2, drivers: List[Driver]
    ) -> None:
        driver = start(drivers, make_protocol_remote(kind, server, 'v1'))
        errors = collect_errors(driver)
        server.push(UNSUPPORTED_PROTOCOL_FRAME)
        wait_until(lambda: len(errors) == 1)

        assert isinstance(errors[0], YnisonServerError)
        assert server.state_count == 1

    def test_connection_type_without_v1_support(
        self, kind: str, server: FakeYnisonServerV2, handler: RecordingHandler, drivers: List[Driver]
    ) -> None:
        driver = start(drivers, make_protocol_player(kind, server, handler, 'auto', ConnectionType.SPECTATOR))
        server.push(UNSUPPORTED_PROTOCOL_FRAME)

        assert isinstance(driver.join(), YnisonProtocolError)


class TestFakeServer:
    def make_command(self, **changes: object) -> v2.PutYnisonStateRequest:
        command = v2.PlayerCommand(play=v2.PlayCommand(), expected_revision='fake-initial').evolve(**changes)

        return v2.PutYnisonStateRequest(player_command=command, rid='fake-rid')

    def test_response_has_request_id(self, shared_v2: SharedStateV2) -> None:
        assert [response.rid for response in shared_v2.apply(self.make_command())] == ['fake-rid']

    def test_command_without_revision_is_rejected(self, shared_v2: SharedStateV2) -> None:
        with pytest.raises(RejectedRequestError, match='expected_revision') as error:
            _ = shared_v2.apply(self.make_command(expected_revision=''))

        assert json.loads(error.value.frame)['error']['grpc_code'] == 3

    @pytest.mark.parametrize(
        ('changes', 'is_rejected'),
        [
            ({'progress_ms': 1200, 'duration_ms': 0}, True),
            ({'progress_ms': 1001, 'duration_ms': 1000}, True),
            ({'progress_ms': -1, 'duration_ms': 1000}, True),
            ({'progress_ms': 1, 'duration_ms': 1000, 'playback_speed': 0.0}, True),
            ({'progress_ms': 1000, 'duration_ms': 1000}, False),
            ({'progress_ms': 0, 'duration_ms': 0}, False),
        ],
        ids=['unknown_duration', 'after_end', 'negative', 'zero_speed', 'end', 'empty'],
    )
    def test_status_is_checked(self, shared_v2: SharedStateV2, changes: Dict[str, object], is_rejected: bool) -> None:
        status = shared_v2.status.evolve(**changes)
        state = shared_v2.player_state.evolve(playing_status=status)
        snapshot = v2.PlayerStateSnapshot(state=state, version=v2.PlayerStateVersion(revision='fake'))
        device = v2.DeviceSnapshot(info=v2.DeviceInfo(device_id='fake'))
        connect = v2.ConnectCommand(player_state_snapshot=snapshot, device_snapshot=device)
        requests = {
            'player_state_command.update_playing_status': v2.PutYnisonStateRequest(
                player_state_command=v2.PlayerStateCommand(update_playing_status=status)
            ),
            'player_state_command.update_state.playing_status': v2.PutYnisonStateRequest(
                player_state_command=v2.PlayerStateCommand(update_state=state)
            ),
            'connect.player_state_snapshot.state.playing_status': v2.PutYnisonStateRequest(connect_command=connect),
        }

        for path, request in requests.items():
            if not is_rejected:
                _ = shared_v2.apply(request)
                continue
            with pytest.raises(RejectedRequestError, match=f'TARGET_CONSTRAINT_VIOLATION, path={path}'):
                _ = shared_v2.apply(request)

    @pytest.mark.parametrize('renews_revision', [False, True])
    def test_pause_on_disconnect(self, shared_v2: SharedStateV2, renews_revision: bool) -> None:
        shared_v2.renews_pause_revision = renews_revision
        version = v2.PlayerStateVersion(revision='own', action_timestamp_ms=1_000)
        assert shared_v2.state.player_state is not None
        shared_v2.state.player_state.version = version

        assert not shared_v2.disconnect(CLIENT_DEVICE_ID, 6_000)
        assert not shared_v2.status.paused
        assert shared_v2.disconnect(PLAYER_DEVICE_ID, 6_000)

        assert (shared_v2.status.paused, shared_v2.status.progress_ms) == (True, 6_000)
        assert shared_v2.state.active_device_id is None
        paused_version = shared_v2.state.player_state.version
        assert paused_version is not None
        assert paused_version.action_timestamp_ms == 1_000
        assert (paused_version.revision != 'own') is renews_revision

    @pytest.mark.parametrize('is_noticed', [False, True])
    def test_connect_snapshot_after_disconnect(self, shared_v2: SharedStateV2, is_noticed: bool) -> None:
        shared_v2.notices_disconnect = is_noticed
        info = shared_v2.get_device(PLAYER_DEVICE_ID).info
        snapshot = v2.PlayerStateSnapshot(
            state=shared_v2.player_state.evolve(
                playing_status=v2.PlayingStatus(progress_ms=20_000, duration_ms=200_000, playback_speed=1.0)
            ),
            version=v2.PlayerStateVersion(revision='own', action_timestamp_ms=1_000),
        )
        device = v2.DeviceSnapshot(info=info, is_currently_active=True, connection_type=v2.ConnectionType.STANDARD)
        command = v2.ConnectCommand(player_state_snapshot=snapshot, device_snapshot=device)

        assert shared_v2.disconnect(PLAYER_DEVICE_ID, 6_000) is is_noticed
        _ = shared_v2.apply(v2.PutYnisonStateRequest(connect_command=command))

        assert shared_v2.state.active_device_id == (None if is_noticed else PLAYER_DEVICE_ID)
        assert shared_v2.status.progress_ms == (1_000 if is_noticed else 20_000)
        shared_v2.notices_disconnect = True
        assert shared_v2.disconnect(PLAYER_DEVICE_ID, 9_000) is not is_noticed
        assert shared_v2.status.progress_ms == (1_000 if is_noticed else 20_000)

    def test_two_queues_are_rejected(self, shared_v2: SharedStateV2) -> None:
        state = shared_v2.player_state
        assert state.queue is not None
        queue = v2.PlayerQueue.from_dict({**state.queue.to_dict(), 'podcast_queue': {'id': 'fake'}})
        command = v2.PlayerStateCommand(update_state=state.evolve(queue=queue))

        with pytest.raises(RejectedRequestError, match='queue oneof'):
            _ = shared_v2.apply(v2.PutYnisonStateRequest(player_state_command=command))

    def test_client_reconnects_after_rejected_command(
        self, kind: str, server: FakeYnisonServerV2, drivers: List[Driver]
    ) -> None:
        driver = start(drivers, make_protocol_remote(kind, server, 'v2'))
        errors = collect_errors(driver)
        driver.client._session._revision = ''
        driver.call('next_track')

        wait_until(lambda: server.v2_count == 2)
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        rejected = [error for error in errors if isinstance(error, YnisonServerError)]
        assert [error.grpc_code for error in rejected] == [3]


class TestUnknownDuration:
    def test_player_survives_pause_and_reconnect(
        self,
        kind: str,
        server: FakeYnisonServerV2,
        shared_v2: SharedStateV2,
        handler: RecordingHandler,
        drivers: List[Driver],
    ) -> None:
        driver = start(drivers, make_protocol_player(kind, server, handler, 'v2'))
        take_activity(driver, handler)
        errors = collect_errors(driver)
        driver.call('play_queue', Queue.from_items((QueueItem(id='1'),)))
        wait_until(lambda: handler.calls[-1:] == [('load', '1', 0, False)])
        wait_until(lambda: shared_v2.track_ids == ['1'])
        driver.call('seek', 30_000)
        driver.call('pause')
        wait_until(lambda: shared_v2.status.paused)

        assert (shared_v2.status.progress_ms, shared_v2.status.duration_ms) == (0, 0)
        assert errors == []

        drop_connection(server)
        wait_until(lambda: server.v2_count == 2)
        wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)
        driver.call('report_progress', 30_000, 90_000)
        wait_until(lambda: shared_v2.status.progress_ms == 30_000)

        assert not any(isinstance(error, YnisonServerError) for error in errors)
        assert server.v2_count == 2


class TestSelection:
    def test_unknown_protocol(self) -> None:
        create: Callable[..., YnisonClient] = YnisonClient

        with pytest.raises(ValueError, match='v3'):
            _ = create('fake-token', protocol='v3')

    def test_default_is_v1(self) -> None:
        assert not YnisonClient('fake-token')._protocol.is_v2

    def test_service_path(self) -> None:
        client = YnisonClient('fake-token', protocol='v2')
        redirect = client._parse_redirect_frame(
            json.dumps({'host': 'fake.host', 'redirect_ticket': 'fake', 'session_id': '1'})
        )

        path = urllib.parse.urlparse(client._state_uri(redirect)).path
        assert path == '/ynison_state.v2.YnisonStateService/PutYnisonState'

    def test_details_in_extra_headers(self) -> None:
        payload: Dict[str, object] = json.loads(UNSUPPORTED_PROTOCOL_FRAME)['error']
        payload['extra_headers'] = payload.pop('details')

        assert parse_fallback(payload) is not None
        assert parse_fallback({**payload, 'grpc_code': 3}) is None
