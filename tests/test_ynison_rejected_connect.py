import time
from typing import Callable, Iterator, List, Optional

import pytest
from typing_extensions import override

pytest.importorskip('websockets')
pytest.importorskip('betterproto')

from yandex_music.exceptions import YnisonServerError
from yandex_music.ynison import _base
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import ConnectionState, Queue, QueueItem

from .ynison_backends import make_protocol_player
from .ynison_drivers import Driver
from .ynison_fake_server import (
    BAD_REQUEST_FRAME,
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    FakeYnisonServer,
    SharedState,
    make_queue,
    make_state,
    wait_until,
)
from .ynison_fake_server_v2 import (
    FakeYnisonServerV2,
    RejectedRequestError,
    SharedStateV2,
    make_v2_state,
)
from .ynison_session_harness import RecordingHandler, foreign_version

ITEMS = (QueueItem(id='a'), QueueItem(id='b'))


class RejectingState(SharedStateV2):
    """Сервер отвергает подключения, пока включён отказ."""

    def __init__(self) -> None:
        super().__init__(make_v2_state())
        self.state.active_device_id = None
        self.rejects_active = False
        self.rejects_state = False
        self.rejects_all = False
        self.rejection_count = 0

    @override
    def apply(self, request: v2.PutYnisonStateRequest) -> List[v2.PutYnisonStateResponse]:
        command = request.connect_command
        if command is not None:
            assert command.device_snapshot is not None
            if self.rejection_count > 0:
                self.rejection_count -= 1
                raise RejectedRequestError('fake: Invalid V2 Connect')
            if self.rejects_all or (self.rejects_active and command.device_snapshot.is_currently_active):
                raise RejectedRequestError('fake: Invalid V2 Connect')

        report = request.player_state_command
        if self.rejects_state and report is not None and report.update_state is not None:
            raise RejectedRequestError('fake: Invalid V2 State')

        return super().apply(request)


@pytest.fixture(autouse=True)
def fast_reconnect(monkeypatch: pytest.MonkeyPatch) -> None:
    def uniform(_a: float, _b: float) -> float:
        return 0.0

    monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 10])
    monkeypatch.setattr(_base.random, 'uniform', uniform)


@pytest.fixture
def shared() -> RejectingState:
    return RejectingState()


@pytest.fixture
def server(shared: RejectingState) -> Iterator[FakeYnisonServerV2]:
    fake = FakeYnisonServerV2(shared.script)
    yield fake
    fake.close()


@pytest.fixture
def handler() -> RecordingHandler:
    return RecordingHandler()


@pytest.fixture(params=['sync', 'async'])
def player(
    request: pytest.FixtureRequest, server: FakeYnisonServerV2, shared: RejectingState, handler: RecordingHandler
) -> Iterator[Driver]:
    driver = make_protocol_player(str(request.param), server, handler, 'v2')
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
    driver.call('play_queue', Queue.from_items(ITEMS))
    wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: len(handler.calls) == 1)
    wait_until(lambda: shared.track_ids == ['a', 'b'])
    yield driver
    driver.close()


def drop(shared: RejectingState, server: FakeYnisonServerV2) -> None:
    shared.state.active_device_id = None
    server._state_connections[-1].close()


def count_connects(server: FakeYnisonServerV2) -> int:
    return sum(request.connect_command is not None for request in server.v2_requests)


def test_player_recovers(
    player: Driver, shared: RejectingState, server: FakeYnisonServerV2, handler: RecordingHandler
) -> None:
    errors: List[Exception] = []
    _ = player.client.on_error(errors.append)
    shared.rejects_active = True
    drop(shared, server)
    wait_until(lambda: count_connects(server) == 3)
    wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: shared.state.active_device_id is not None and shared.track_ids == ['a', 'b'])
    player.call('next_track')
    wait_until(lambda: shared.queue.current_playable_index == 1)
    wait_until(lambda: [call[:2] for call in handler.calls] == [('load', 'a'), ('load', 'b')])

    assert sum(isinstance(error, YnisonServerError) for error in errors) == 1
    assert count_connects(server) == 3
    assert [item.id for item in player.client.playback_state.queue.items] == ['a', 'b']


def edit_offline(player: Driver, monkeypatch: pytest.MonkeyPatch, drop_connection: Callable[[], None]) -> None:
    get_delay = player.client._next_reconnect_delay
    pauses = [0.5]

    def get_delay_with_pause() -> float:
        return get_delay() + (pauses.pop() if len(pauses) > 0 else 0)

    monkeypatch.setattr(player.client, '_next_reconnect_delay', get_delay_with_pause)
    drop_connection()
    wait_until(lambda: player.client.connection_state is ConnectionState.CONNECTING)
    player.call('play_queue', Queue.from_items((QueueItem(id='x'), QueueItem(id='y'))))


@pytest.mark.parametrize('count', [1, 2, 3])
def test_offline_edit_reaches_server(
    player: Driver,
    shared: RejectingState,
    server: FakeYnisonServerV2,
    monkeypatch: pytest.MonkeyPatch,
    count: int,
) -> None:
    shared.rejection_count = count
    edit_offline(player, monkeypatch, lambda: drop(shared, server))
    wait_until(lambda: shared.track_ids == ['x', 'y'])
    wait_until(lambda: shared.state.active_device_id == CLIENT_DEVICE_ID)

    assert shared.rejection_count == 0
    assert count_connects(server) == count + 2


class RejectingStateV1(SharedState):
    """Сервер первой версии с чужой очередью. Отвергает состояния активного плеера, пока включён отказ."""

    def __init__(self) -> None:
        super().__init__(make_state(active=False))
        self.rejects_connect = False
        self.rejects_state = False
        self.rejection_count = 0

    @override
    def get_rejection(self, request: ynison_state.PutYnisonStateRequest) -> Optional[str]:
        data = request.to_dict()
        if 'updateFullState' in data and self.rejection_count > 0:
            self.rejection_count -= 1
            return BAD_REQUEST_FRAME.replace('0:1000:5000:30000', '0:100:100:100')

        is_active_connect = 'updateFullState' in data and request.update_full_state.is_currently_active
        if (self.rejects_connect and is_active_connect) or (self.rejects_state and 'updatePlayerState' in data):
            return BAD_REQUEST_FRAME

        return super().get_rejection(request)


class TestV1:
    @pytest.fixture
    def shared_v1(self) -> RejectingStateV1:
        return RejectingStateV1()

    @pytest.fixture
    def server_v1(self, shared_v1: RejectingStateV1) -> Iterator[FakeYnisonServer]:
        fake = FakeYnisonServer()
        fake.default_state_script = shared_v1.script
        yield fake
        fake.close()

    @pytest.fixture(params=['sync', 'async'])
    def player_v1(
        self,
        request: pytest.FixtureRequest,
        server_v1: FakeYnisonServer,
        shared_v1: RejectingStateV1,
        handler: RecordingHandler,
    ) -> Iterator[Driver]:
        driver = make_protocol_player(str(request.param), server_v1, handler, 'v1')
        driver.start()
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        driver.call('play_queue', Queue.from_items(ITEMS))
        wait_until(lambda: driver.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: len(handler.calls) == 1)
        wait_until(lambda: self.get_server_ids(shared_v1) == ['a', 'b'])
        yield driver
        driver.close()

    def drop(self, shared: RejectingStateV1, server: FakeYnisonServer) -> None:
        with shared._send_lock:
            shared.state.active_device_id_optional = ''
            shared.state.player_state = make_state().player_state
            shared.state.player_state.player_queue.version = ynison_state.UpdateVersion(PLAYER_DEVICE_ID, 777, 5)
        server._state_connections[-1].close()

    def get_server_ids(self, shared: RejectingStateV1) -> List[str]:
        return [item.playable_id for item in shared.state.player_state.player_queue.playable_list]

    def get_local_ids(self, player: Driver) -> List[str]:
        return [item.id for item in player.client.playback_state.queue.items]

    def test_player_recovers(
        self, player_v1: Driver, shared_v1: RejectingStateV1, server_v1: FakeYnisonServer, handler: RecordingHandler
    ) -> None:
        errors: List[Exception] = []
        _ = player_v1.client.on_error(errors.append)
        shared_v1.rejects_connect = True
        self.drop(shared_v1, server_v1)
        wait_until(lambda: self.get_server_ids(shared_v1) == ['a', 'b'])
        wait_until(lambda: player_v1.client.connection_state is ConnectionState.ACTIVE)

        assert self.get_local_ids(player_v1) == ['a', 'b']
        assert sum(isinstance(error, YnisonServerError) for error in errors) == 1
        assert server_v1.state_count == 3
        assert [call[:2] for call in handler.calls] == [('load', 'a')]

    def test_state_is_rejected_too(
        self, player_v1: Driver, shared_v1: RejectingStateV1, server_v1: FakeYnisonServer, handler: RecordingHandler
    ) -> None:
        shared_v1.rejects_connect = True
        shared_v1.rejects_state = True
        self.drop(shared_v1, server_v1)
        wait_until(lambda: server_v1.state_count == 4)
        wait_until(lambda: player_v1.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: shared_v1.state.active_device_id_optional == CLIENT_DEVICE_ID)
        with shared_v1.edit(server_v1) as state:
            state.player_state.player_queue.version = ynison_state.UpdateVersion(PLAYER_DEVICE_ID, 778, 6)
            shared_v1.get_device(CLIENT_DEVICE_ID).info.title = 'edited'
        # Отвергнутая очередь должна прийти до next_track: после него защита снята, и плеер примет её как новую.
        wait_until(lambda: 'edited' in [device.title for device in player_v1.client.playback_state.devices])
        player_v1.call('pause')
        wait_until(lambda: [call[0] for call in handler.calls] == ['load', 'pause'])

        assert self.get_local_ids(player_v1) == ['a', 'b']
        assert server_v1.state_count == 4

        shared_v1.rejects_state = False
        player_v1.call('next_track')
        wait_until(lambda: self.get_server_ids(shared_v1) == ['a', 'b'])
        assert self.get_local_ids(player_v1) == ['a', 'b']

    @pytest.mark.parametrize('count', [1, 2, 3])
    def test_offline_edit_reaches_server(
        self,
        player_v1: Driver,
        shared_v1: RejectingStateV1,
        server_v1: FakeYnisonServer,
        monkeypatch: pytest.MonkeyPatch,
        count: int,
    ) -> None:
        shared_v1.rejection_count = count
        edit_offline(player_v1, monkeypatch, lambda: self.drop(shared_v1, server_v1))
        wait_until(lambda: self.get_server_ids(shared_v1) == ['x', 'y'])

        assert shared_v1.rejection_count == 0
        assert server_v1.state_count == count + 2
        assert self.get_local_ids(player_v1) == ['x', 'y']

    @pytest.mark.parametrize('count', [1, 2, 3])
    def test_foreign_changes_after_rejections(
        self,
        player_v1: Driver,
        shared_v1: RejectingStateV1,
        server_v1: FakeYnisonServer,
        handler: RecordingHandler,
        count: int,
    ) -> None:
        shared_v1.rejection_count = count
        self.drop(shared_v1, server_v1)
        wait_until(lambda: self.get_server_ids(shared_v1) == ['a', 'b'])
        wait_until(lambda: player_v1.client.connection_state is ConnectionState.ACTIVE)
        with shared_v1.edit(server_v1) as state:
            state.player_state.status.paused = True
            state.player_state.status.version = foreign_version(901)
        wait_until(lambda: ('pause',) in handler.calls)
        with shared_v1.edit(server_v1) as state:
            state.player_state.player_queue.current_playable_index = 1
            state.player_state.player_queue.version = foreign_version(902)
        wait_until(lambda: [call[1] for call in handler.calls if call[0] == 'load'] == ['a', 'b'])

    def test_foreign_changes_after_rejected_state(
        self, player_v1: Driver, shared_v1: RejectingStateV1, server_v1: FakeYnisonServer, handler: RecordingHandler
    ) -> None:
        version = shared_v1.state.player_state.status.version
        player_v1.call('seek', 60_000)
        wait_until(lambda: shared_v1.state.player_state.status.version != version)
        shared_v1.rejects_connect = True
        shared_v1.rejects_state = True
        self.drop(shared_v1, server_v1)
        wait_until(lambda: server_v1.state_count == 4)
        wait_until(lambda: player_v1.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: shared_v1.state.player_state.status.version.device_id == CLIENT_DEVICE_ID)
        with shared_v1.edit(server_v1) as state:
            state.player_state.player_queue.current_playable_index = 1
            state.player_state.player_queue.version = foreign_version(901)
            state.player_state.status.progress_ms = 0
            state.player_state.status.duration_ms = 200_000
            state.player_state.status.version = foreign_version(901)
        time.sleep(0.1)
        with shared_v1.edit(server_v1) as state:
            state.player_state.status.progress_ms = 90_000
            state.player_state.status.version = foreign_version(902)
        wait_until(lambda: len(handler.calls) > 2)
        with shared_v1.edit(server_v1) as state:
            state.player_state.status.paused = True
            state.player_state.status.version = foreign_version(903)
        wait_until(lambda: ('pause',) in handler.calls)

        assert [call[0] for call in handler.calls] == ['load', 'seek', 'seek', 'pause']
        assert abs(player_v1.client.playback_state.status.position_ms - 90_000) < 5000
        assert self.get_local_ids(player_v1) == ['a', 'b']

        with shared_v1.edit(server_v1) as state:
            state.player_state.player_queue = make_queue(5)
            state.player_state.player_queue.version = foreign_version(904)
        wait_until(lambda: len(self.get_local_ids(player_v1)) == 5)

        assert server_v1.state_count == 4
        assert self.get_server_ids(shared_v1) == self.get_local_ids(player_v1)


def test_status_of_dropped_queue(
    player: Driver, shared: RejectingState, server: FakeYnisonServerV2, handler: RecordingHandler
) -> None:
    snapshot = shared.state.player_state
    player.call('seek', 60_000)
    wait_until(lambda: shared.state.player_state is not snapshot)
    shared.rejects_active = True
    shared.rejects_state = True
    shared.state.player_state = make_v2_state().player_state
    drop(shared, server)
    wait_until(lambda: count_connects(server) == 4)
    wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: shared.state.active_device_id == CLIENT_DEVICE_ID)

    def edit_status(progress_ms: int, paused: bool, revision: str) -> v2.PlayerStateVersion:
        status = shared.status.evolve(progress_ms=progress_ms, duration_ms=200_000, paused=paused)
        assert shared.state.player_state is not None
        shared.state.player_state.state = shared.player_state.evolve(playing_status=status)
        version = shared.state.player_state.version = v2.PlayerStateVersion(revision=revision)

        return version

    shared._select(1)
    _ = edit_status(0, False, 'next')
    shared.push(server, shared.make_state_update())
    time.sleep(0.1)
    version = edit_status(90_000, False, 'seek')
    command = v2.PlayerStateCommand(update_playing_status=shared.status, version=version)
    shared.push(server, v2.PutYnisonStateResponse(forwarded_player_state_command=command))
    wait_until(lambda: len(handler.calls) > 2)
    version = edit_status(90_000, True, 'pause')
    command = v2.PlayerStateCommand(update_playing_status=shared.status, version=version)
    shared.push(server, v2.PutYnisonStateResponse(forwarded_player_state_command=command))
    wait_until(lambda: ('pause',) in handler.calls)

    assert [call[0] for call in handler.calls] == ['load', 'seek', 'seek', 'pause']
    assert abs(player.client.playback_state.status.position_ms - 90_000) < 5000
    assert [item.id for item in player.client.playback_state.queue.items] == ['a', 'b']


def test_empty_snapshot_is_rejected(player: Driver, shared: RejectingState, server: FakeYnisonServerV2) -> None:
    shared.rejects_all = True
    drop(shared, server)
    wait_until(lambda: count_connects(server) >= 4)
    commands = [item.connect_command for item in server.v2_requests if item.connect_command is not None]
    snapshots = [command.device_snapshot for command in commands if command.device_snapshot is not None]

    assert [snapshot.is_currently_active for snapshot in snapshots[:4]] == [False, True, False, False]
    assert [item.id for item in player.client.playback_state.queue.items] == ['a', 'b']

    shared.rejects_all = False
    wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
