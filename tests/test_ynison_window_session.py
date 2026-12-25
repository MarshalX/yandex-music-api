"""Очередь длиннее окна в сессии: команды с индексом и переподключение."""

import random
from typing import Iterator, List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonConflictError, YnisonError, YnisonQueueBoundaryError
from yandex_music.ynison import _base
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    MoveItemCommand,
    NextTrackCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    RemoveItemsCommand,
)
from yandex_music.ynison._core.window import WINDOW_SIZE
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import ConnectionState, Queue, QueueItem, StateVersion

from .test_ynison_session_v2 import Harness
from .ynison_backends import V1Backend, make_protocol_player, make_protocol_remote, make_shared_v1, make_shared_v2
from .ynison_drivers import Driver
from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, make_queue, make_state, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2, SharedStateV2
from .ynison_session_harness import RecordingHandler, SessionHarness, foreign_version, make_rng, own_state

SIZE = 600
POSITIONS = [0, 10, 300, 590, 599]


def make_long_queue(size: int, position: int, rng: Optional[random.Random] = None) -> Queue:
    queue = Queue.from_items(tuple(QueueItem(id=str(index)) for index in range(size)), current_index=position)
    if rng is None:
        return queue

    queue = queue_ops.set_shuffle(queue, enabled=True, rng=rng)

    return queue_ops.select(queue, queue_ops.get_play_order(queue)[position])


def get_ids(queue: Queue) -> List[str]:
    return [item.id for item in queue.items]


def get_state_command(harness: Harness) -> v2.PlayerStateCommand:
    commands = [request.player_state_command for request in harness.sent if request.player_state_command is not None]

    return next(command for command in reversed(commands) if command.update_state is not None)


def get_window(harness: Harness) -> Tuple[List[str], int, str]:
    """Возвращает треки, текущий индекс и версию последнего отправленного окна."""
    command = get_state_command(harness)
    assert command.update_state is not None
    assert command.update_state.queue is not None
    assert command.update_state.queue.wave_queue is not None
    assert command.version is not None
    queue = command.update_state.queue.wave_queue
    ids = [item.track.id for item in queue.playable_list if item.track is not None]

    return ids, queue.current_playable_index, command.version.revision


def forward(harness: Harness, command: v2.PlayerCommand, revision: str) -> None:
    harness.receive(v2.PutYnisonStateResponse(forwarded_player_command=command.evolve(expected_revision=revision)))


@pytest.fixture(params=[False, True], ids=['order', 'shuffle'])
def is_shuffled(request: pytest.FixtureRequest) -> bool:
    return bool(request.param)


@pytest.fixture(params=POSITIONS)
def player(request: pytest.FixtureRequest, is_shuffled: bool) -> Harness:
    harness = Harness()
    queue = make_long_queue(SIZE, int(request.param), make_rng(1) if is_shuffled else None)
    harness.run(harness.session.execute(PlayQueueCommand(queue)))
    harness.deliver()
    harness.handler.calls.clear()

    return harness


class TestForwardedCommand:
    """Активное устройство выполняет команду пульта, который видел только окно."""

    @pytest.mark.parametrize('index', [0, 80, WINDOW_SIZE - 1])
    def test_play_item(self, player: Harness, index: int) -> None:
        window, _, revision = get_window(player)
        forward(player, v2.PlayerCommand(play_item=v2.PlayItemCommand(index=index)), revision)

        assert player.handler.calls[0][:2] == ('load', window[index])
        assert player.errors == []

    def test_remove(self, player: Harness) -> None:
        window, current, revision = get_window(player)
        before = get_ids(player.session.state.queue)
        indices = [index for index in (0, 80, 81, WINDOW_SIZE - 1) if index != current]
        command = v2.RemovePlayableFromQueueCommand(indices=indices)
        forward(player, v2.PlayerCommand(remove_from_queue=command), revision)

        removed = {window[index] for index in indices}
        assert get_ids(player.session.state.queue) == [item for item in before if item not in removed]

    @pytest.mark.parametrize(('source', 'target'), [(0, 149), (149, 0), (40, 90), (90, 40), (5, 6), (6, 5), (7, 7)])
    def test_move(self, player: Harness, source: int, target: int) -> None:
        window, _, revision = get_window(player)
        before = get_ids(player.session.state.queue)
        command = v2.MovePlayableInQueueCommand(source_index=source, destination_index=target)
        forward(player, v2.PlayerCommand(move_in_queue=command), revision)
        moved = window.pop(source)
        window.insert(target, moved)

        after = get_ids(player.session.state.queue)
        visible = set(window)
        assert [item for item in after if item in visible] == window
        assert [item for item in after if item != moved] == [item for item in before if item != moved]
        assert source != target or after == before

    @pytest.mark.parametrize('place', [0, 1, 80, WINDOW_SIZE, None])
    def test_insert(self, player: Harness, place: Optional[int]) -> None:
        window, _, revision = get_window(player)
        before = get_ids(player.session.state.queue)
        command = v2.AddTracksToQueueCommand(tracks=[v2.Track(id='new')], insert_index=place)
        forward(player, v2.PlayerCommand(add_tracks_to_queue=command), revision)

        after = get_ids(player.session.state.queue)
        index = after.index('new')
        assert [item for item in after if item != 'new'] == before
        if place is None:
            assert index == SIZE
        elif place == 0:
            assert after[index + 1] == window[0]
        else:
            assert after[index - 1] == window[place - 1]

    def test_insert_next(self, player: Harness) -> None:
        _, current, revision = get_window(player)
        command = v2.AddTracksToQueueCommand(tracks=[v2.Track(id='new')], insert_index=current + 1)
        forward(player, v2.PlayerCommand(add_tracks_to_queue=command), revision)
        player.run(player.session.execute(NextTrackCommand()))

        assert player.handler.calls[-1][:2] == ('load', 'new')

    def test_window_of_command_revision(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        for index in (100, 400):
            player.run(player.session.execute(PlayIndexCommand(index)))
        assert get_window(player)[0] != window

        forward(player, v2.PlayerCommand(play_item=v2.PlayItemCommand(index=70)), revision)

        assert player.handler.calls[-1][:2] == ('load', window[70])
        assert player.errors == []

    def test_window_after_status_report(self, player: Harness) -> None:
        window, _, _ = get_window(player)
        player.run(player.session.report_paused(paused=True, position_ms=1000))
        command = player.sent[-1].player_state_command
        assert command is not None
        assert command.update_playing_status is not None
        assert command.version is not None
        forward(player, v2.PlayerCommand(play_item=v2.PlayItemCommand(index=70)), command.version.revision)

        assert player.handler.calls[-1][:2] == ('load', window[70])

    @pytest.mark.parametrize(
        'command',
        [
            v2.PlayerCommand(play_item=v2.PlayItemCommand(index=WINDOW_SIZE)),
            v2.PlayerCommand(remove_from_queue=v2.RemovePlayableFromQueueCommand(indices=[0, WINDOW_SIZE])),
            v2.PlayerCommand(
                move_in_queue=v2.MovePlayableInQueueCommand(source_index=0, destination_index=WINDOW_SIZE)
            ),
            v2.PlayerCommand(move_in_queue=v2.MovePlayableInQueueCommand(source_index=WINDOW_SIZE)),
            v2.PlayerCommand(
                add_tracks_to_queue=v2.AddTracksToQueueCommand(
                    tracks=[v2.Track(id='new')], insert_index=WINDOW_SIZE + 1
                )
            ),
        ],
        ids=['play', 'remove', 'move_to', 'move_from', 'insert'],
    )
    def test_index_outside_window(self, player: Harness, command: v2.PlayerCommand) -> None:
        before = player.session.state.queue
        forward(player, command, get_window(player)[2])

        assert [type(error) for error in player.errors] == [YnisonConflictError]
        assert player.session.state.queue.items == before.items
        assert player.session.state.queue.current_index == before.current_index
        assert player.handler.calls == []

    def test_unknown_revision(self, player: Harness) -> None:
        before = player.session.state.queue
        forward(player, v2.PlayerCommand(play_item=v2.PlayItemCommand(index=0)), 'fake-unknown')

        assert [type(error) for error in player.errors] == [YnisonConflictError]
        assert player.session.state.queue.current_index == before.current_index


class TestSentCommand:
    """Пульт хранит полную очередь, а активное устройство видит только окно."""

    @pytest.fixture
    def remote(self, player: Harness) -> Harness:
        player.shared.state.active_device_id = PLAYER_DEVICE_ID
        player.receive(player.shared.make_active_device_update())
        assert not player.session.is_active
        assert len(player.session.state.queue.items) == SIZE
        player.sent.clear()

        return player

    def find(self, remote: Harness, slot: int) -> int:
        return get_ids(remote.session.state.queue).index(remote.shared.track_ids[slot])

    def send(self, remote: Harness, command: Command) -> v2.PlayerCommand:
        remote.run(remote.session.execute(command))
        message = remote.sent[-1].player_command
        assert message is not None

        return message

    def test_indices(self, remote: Harness) -> None:
        play = self.send(remote, PlayIndexCommand(self.find(remote, 80)))
        assert play.play_item == v2.PlayItemCommand(index=80)

    def test_edits(self, remote: Harness) -> None:
        expected = list(remote.shared.track_ids)
        first, second = self.find(remote, 3), self.find(remote, 90)
        remove = self.send(remote, RemoveItemsCommand((first, second)))

        assert remove.remove_from_queue == v2.RemovePlayableFromQueueCommand(indices=[3, 90])
        assert remote.shared.track_ids == [item for item in expected if item not in (expected[3], expected[90])]

    @pytest.mark.parametrize(('source', 'target'), [(3, 90), (90, 3), (5, 6), (6, 5)])
    def test_move(self, remote: Harness, source: int, target: int) -> None:
        command = MoveItemCommand(self.find(remote, source), self.find(remote, target))
        move = self.send(remote, command)

        assert move.move_in_queue == v2.MovePlayableInQueueCommand(source_index=source, destination_index=target)

    def test_insert(self, remote: Harness) -> None:
        item = QueueItem(id='new')
        after_visible = self.send(remote, AddTracksCommand((item,), at=self.find(remote, 40) + 1))
        assert after_visible.add_tracks_to_queue is not None
        assert after_visible.add_tracks_to_queue.insert_index == 41

    def test_insert_last(self, remote: Harness) -> None:
        last = self.send(remote, AddTracksCommand((QueueItem(id='new'),)))
        assert last.add_tracks_to_queue is not None
        assert last.add_tracks_to_queue.insert_index is None

    def test_hidden_item(self, remote: Harness) -> None:
        visible = set(remote.shared.track_ids)
        hidden = next(index for index, item in enumerate(get_ids(remote.session.state.queue)) if item not in visible)

        for command in (PlayIndexCommand(hidden), RemoveItemsCommand((hidden,)), MoveItemCommand(hidden, hidden + 1)):
            with pytest.raises(YnisonQueueBoundaryError):
                _ = remote.session.execute(command)

        assert remote.sent == []


class TestReconnect:
    """Первый фрейм после обрыва содержит окно, а не всю очередь."""

    @pytest.fixture
    def remote(self) -> SessionHarness:
        harness = SessionHarness(can_be_player=False)
        _ = harness.connect()
        _ = harness.receive(make_state())
        self.play(harness)

        return harness

    @pytest.fixture
    def active(self) -> SessionHarness:
        harness = SessionHarness()
        harness.become_active()
        self.play(harness)

        return harness

    def play(self, harness: SessionHarness) -> None:
        _ = harness.run(harness.session.execute(PlayQueueCommand(make_long_queue(1000, 500))))

    def reconnect(self, harness: SessionHarness) -> ynison_state.PlayerQueue:
        window = harness.last.update_player_state.player_state.player_queue
        _ = harness.run(harness.session.lose_connection())
        _ = harness.connect()

        return ynison_state.PlayerQueue().from_dict(window.to_dict())

    def test_remote_same_window(self, remote: SessionHarness) -> None:
        window = self.reconnect(remote)
        _ = remote.receive(make_state(queue=window))

        assert get_ids(remote.session.state.queue) == get_ids(make_long_queue(1000, 500))
        assert remote.session.state.queue.current_index == 500

    @pytest.mark.parametrize('step', [1, 60])
    def test_remote_shifted_window(self, remote: SessionHarness, step: int) -> None:
        window = self.reconnect(remote)
        start = 500 - WINDOW_SIZE // 2 + step
        for offset, playable in enumerate(window.playable_list):
            playable.playable_id = str(start + offset)
        window.version = foreign_version(77)
        _ = remote.receive(make_state(queue=window))

        assert get_ids(remote.session.state.queue) == get_ids(make_long_queue(1000, 500))
        assert remote.session.state.queue.current_index == 500 + step

    def test_remote_edited_window(self, remote: SessionHarness) -> None:
        window = self.reconnect(remote)
        removed = window.playable_list.pop().playable_id
        window.version = foreign_version(77)
        _ = remote.receive(make_state(queue=window))

        assert removed not in get_ids(remote.session.state.queue)
        assert len(remote.session.state.queue.items) == 999

    def test_remote_other_queue(self, remote: SessionHarness) -> None:
        _ = self.reconnect(remote)
        other = make_queue(3, 1)
        other.version = foreign_version(77)
        _ = remote.receive(make_state(queue=other))

        assert get_ids(remote.session.state.queue) == ['1000', '1001', '1002']

    @pytest.mark.parametrize('is_foreign', [False, True])
    def test_player_keeps_queue(self, active: SessionHarness, is_foreign: bool) -> None:
        window = self.reconnect(active)
        if is_foreign:
            window.version = foreign_version(77)
        _ = active.receive(own_state(queue=window))

        assert get_ids(active.session.state.queue) == get_ids(make_long_queue(1000, 500))
        assert active.session.state.queue.current_index == 500

    def test_player_gives_activity_away(self, active: SessionHarness) -> None:
        window = self.reconnect(active)
        window.version = foreign_version(77)
        _ = active.receive(make_state(queue=window))

        assert not active.session.is_active
        assert len(active.session.state.queue.items) == 1000

    def test_change_after_mirrored_command(self, remote: SessionHarness) -> None:
        window = remote.last.update_player_state.player_state.player_queue
        version = StateVersion(id='777', device_id=CLIENT_DEVICE_ID, timestamp_ms=remote.now_ms)
        _ = remote.run(remote.session.mirror(NextTrackCommand(), version, version))
        window.current_playable_index += 2
        window.version = foreign_version(77)
        _ = remote.receive(make_state(queue=window))

        assert len(remote.session.state.queue.items) == 1000
        assert remote.session.state.queue.current_index == 502

    def test_rejected_edit_keeps_queue(self, remote: SessionHarness) -> None:
        window = remote.last.update_player_state.player_state.player_queue
        remote.session.reject_edits()
        window.version = foreign_version(77)
        _ = remote.receive(make_state(queue=window))

        assert len(remote.session.state.queue.items) == 1000
        assert not any(isinstance(error, YnisonError) for error in remote.errors)


@pytest.fixture(params=['sync', 'async'])
def kind(request: pytest.FixtureRequest) -> str:
    return str(request.param)


class TestClientV1:
    """Пульт первой версии протокола с очередью из 1000 треков."""

    @pytest.fixture
    def backend(self, monkeypatch: pytest.MonkeyPatch) -> Iterator[V1Backend]:
        monkeypatch.setattr(_base, '_DEFAULT_BACKOFF_MS', [0, 10])
        shared = make_shared_v1()
        server = FakeYnisonServerV2(make_shared_v2().script)
        server.default_state_script = shared.script
        yield V1Backend(server, shared)
        server.close()

    @pytest.fixture
    def remote(self, kind: str, backend: V1Backend) -> Iterator[Driver]:
        driver = make_protocol_remote(kind, backend._server, 'v1')
        driver.start()
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        driver.call('play_queue', make_long_queue(1000, 500))
        wait_until(lambda: len(backend.track_ids) == WINDOW_SIZE)
        wait_until(lambda: not driver.client._session.has_pending_edits())
        yield driver
        driver.close()

    def check(self, remote: Driver, current: int) -> None:
        wait_until(lambda: remote.client.playback_state.queue.current_index == current)
        assert get_ids(remote.client.playback_state.queue) == get_ids(make_long_queue(1000, 0))

    def test_foreign_next(self, remote: Driver, backend: V1Backend) -> None:
        remote.call('next_track')
        wait_until(lambda: backend.track_ids[backend.index] == '501')
        backend.press_next()

        self.check(remote, 502)

    def test_reconnect(self, remote: Driver, backend: V1Backend) -> None:
        count = len(backend._server._state_connections)
        backend._server._state_connections[-1].close()
        wait_until(lambda: len(backend._server._state_connections) > count)
        wait_until(lambda: remote.client.connection_state is ConnectionState.PASSIVE)
        backend.press_next()

        self.check(remote, 501)


class TestClientV2:
    """Плеер второй версии протокола с очередью из 600 треков."""

    @pytest.fixture
    def shared(self) -> SharedStateV2:
        return make_shared_v2()

    @pytest.fixture
    def server(self, shared: SharedStateV2) -> Iterator[FakeYnisonServerV2]:
        fake = FakeYnisonServerV2(shared.script)
        yield fake
        fake.close()

    @pytest.fixture
    def handler(self) -> RecordingHandler:
        return RecordingHandler()

    @pytest.fixture(params=[0, 300, 599])
    def player(
        self,
        request: pytest.FixtureRequest,
        kind: str,
        is_shuffled: bool,
        server: FakeYnisonServerV2,
        shared: SharedStateV2,
        handler: RecordingHandler,
    ) -> Iterator[Driver]:
        driver = make_protocol_player(kind, server, handler, 'v2')
        driver.start()
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        driver.call('activate')
        wait_until(lambda: len(handler.calls) > 0)
        queue = make_long_queue(SIZE, int(request.param), make_rng(1) if is_shuffled else None)
        driver.call('play_queue', queue)
        wait_until(lambda: len(shared.track_ids) == WINDOW_SIZE)
        yield driver
        driver.close()

    def get_revision(self, shared: SharedStateV2) -> str:
        assert shared.state.player_state is not None
        assert shared.state.player_state.version is not None

        return shared.state.player_state.version.revision

    def test_command_after_shift(
        self, player: Driver, server: FakeYnisonServerV2, shared: SharedStateV2, handler: RecordingHandler
    ) -> None:
        window = shared.track_ids
        revision = self.get_revision(shared)
        player.call('play_index', 450)
        wait_until(lambda: self.get_revision(shared) != revision)
        command = v2.PlayerCommand(play_item=v2.PlayItemCommand(index=20), expected_revision=revision)
        shared.forward(server, command)

        wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', window[20])])

    def test_command_to_other_device(self, player: Driver, server: FakeYnisonServerV2, shared: SharedStateV2) -> None:
        shared.state.active_device_id = PLAYER_DEVICE_ID
        shared.push(server, shared.make_active_device_update())
        wait_until(lambda: player.client.connection_state is ConnectionState.PASSIVE)
        ids = get_ids(player.client.playback_state.queue)
        assert len(ids) == SIZE

        expected = shared.track_ids[20]
        player.call('play_index', ids.index(expected))
        wait_until(lambda: shared.track_ids[shared.queue.current_playable_index] == expected)
