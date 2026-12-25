"""Пульт и плеер на этой библиотеке правят одну длинную очередь."""

from dataclasses import replace
from typing import List

import pytest

pytest.importorskip('websockets')
pytest.importorskip('betterproto')

from yandex_music.exceptions import YnisonNoActiveDeviceError, YnisonQueueBoundaryError
from yandex_music.ynison import messages
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    MoveItemCommand,
    NextTrackCommand,
    PauseCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    RemoveItemsCommand,
    SetShuffleCommand,
)
from yandex_music.ynison._core.versions import VersionLinker, is_linked_version, link_version
from yandex_music.ynison._core.window import WINDOW_LIMIT, WINDOW_SIZE, edit_window, make_window, merge_window
from yandex_music.ynison.playback import Queue, QueueItem, Source, StateVersion

from .ynison_session_harness import make_rng
from .ynison_two_devices import PLAYER_ID, Device, TwoDevices, TwoDevicesV2, get_ids


def make_items(names: List[str]) -> List[QueueItem]:
    return [QueueItem(id=name) for name in names]


def make_queue(size: int, current_index: int) -> Queue:
    items = make_items([f't{index}' for index in range(size)])

    return Queue.from_items(items, source=Source.playlist('fake:1'), current_index=current_index)


class TestModel:
    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('size', [100, 170, 600])
    def test_edits_in_turn(self, size: int, is_shuffled: bool) -> None:
        devices = TwoDevices(1, size, is_shuffled)

        log = devices.run_in_turn(12)

        assert devices.problems == [], log

    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('size', [170, 600])
    @pytest.mark.parametrize('seed', range(3))
    def test_edits_at_once(self, seed: int, size: int, is_shuffled: bool) -> None:
        devices = TwoDevices(seed, size, is_shuffled)

        log = devices.run(30)

        assert devices.problems == [], log

    @pytest.mark.parametrize(('seed', 'is_shuffled', 'backlog'), [(18, True, 2), (25, False, 9), (11, True, 9)])
    def test_window_shifts_before_edit_arrives(self, seed: int, is_shuffled: bool, backlog: int) -> None:
        devices = TwoDevices(seed, 170, is_shuffled, backlog=backlog)

        log = devices.run(40)

        assert devices.problems == [], log


class TestModelV2:
    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('size', [100, 600])
    def test_edits_at_once(self, size: int, is_shuffled: bool) -> None:
        devices = TwoDevicesV2(1, size, is_shuffled)

        log = devices.run(40)

        assert devices.problems == [], log

    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_shuffle_sends_new_window(self, is_shuffled: bool) -> None:
        devices = TwoDevicesV2(1, 600, is_shuffled, loss=0)

        devices.remote.execute(SetShuffleCommand(enabled=not is_shuffled))
        devices.deliver_all()
        shown = get_ids(make_window(devices.player.queue).queue)
        removed = devices.remote.queue.items[3].id
        devices.remote.execute(RemoveItemsCommand((3,)))
        devices.deliver_all()

        assert removed in shown
        assert removed not in get_ids(devices.player.queue)
        assert len(devices.player.queue.items) == 599

    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('size', [100, 600])
    def test_edits_in_turn(self, size: int, is_shuffled: bool) -> None:
        devices = TwoDevicesV2(1, size, is_shuffled, loss=0)

        log = devices.run_in_turn(20)

        assert devices.problems == [], log

    @pytest.mark.parametrize('has_new_revision', [False, True])
    def test_player_reconnects(self, has_new_revision: bool) -> None:
        devices = TwoDevicesV2(1, 100, False, loss=0)
        devices.player.run(devices.player.session.report_progress(20_000, 300_000))
        devices.deliver_all()
        remote = devices.remote.session
        names = get_ids(devices.remote.queue)
        assert not remote.state.status.paused

        devices.now_ms += 8_000
        devices.disconnect_player(has_new_revision)
        devices.deliver_all()
        devices.now_ms += 5_000

        assert remote.state.active_device_id is None
        assert remote.state.status.paused
        assert remote.state.status.get_position_ms(devices.now_ms) == pytest.approx(28_000, abs=100)
        assert get_ids(devices.remote.queue) == names
        with pytest.raises(YnisonNoActiveDeviceError):
            devices.remote.execute(NextTrackCommand())

        devices.connect_player()
        devices.deliver_all()

        assert remote.state.active_device_id == PLAYER_ID
        for session in (devices.player.session, remote):
            assert not session.state.status.paused
            assert session.state.status.get_position_ms(devices.now_ms) == pytest.approx(33_000, abs=100)
        assert get_ids(devices.remote.queue) == names
        assert has_new_revision or devices.player.errors == []
        assert devices.remote.errors == []

        devices.remote.execute(PauseCommand())
        devices.deliver_all()
        assert devices.player.session.state.status.paused
        assert remote.state.status.paused


class TestRemoteWindow:
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_first_addition_keeps_received_window(self, is_shuffled: bool) -> None:
        devices = TwoDevices(0, 600, is_shuffled)
        received = set(get_ids(devices.remote.queue))

        devices.remote.execute(AddTracksCommand((QueueItem(id='new'),)))

        sent = {item.playable_id for item in devices.shared.state.player_state.player_queue.playable_list}
        assert sent == received | {'new'}
        devices.deliver_all()
        assert len(devices.player.queue.items) == 601

    def test_window_does_not_move_with_current(self) -> None:
        devices = TwoDevices(0, 600, False)
        received = get_ids(devices.remote.queue)

        for _ in range(3):
            devices.remote.execute(NextTrackCommand())

        assert get_ids(devices.remote.queue) == received
        assert len(devices.shared.state.player_state.player_queue.playable_list) == WINDOW_SIZE

    def test_additions_are_cut_at_limit(self) -> None:
        devices = TwoDevices(0, 600, False)

        for step in range(8):
            items = tuple(make_items([f'new{step}-{index}' for index in range(10)]))
            devices.remote.execute(AddTracksCommand(items, at=devices.remote.queue.current_index + 1))
            devices.deliver_all()
            devices.check_originals()

        assert len(devices.shared.state.player_state.player_queue.playable_list) == WINDOW_LIMIT
        assert len(devices.player.queue.items) == 680
        assert devices.problems == []

    def test_new_queue_replaces_window(self) -> None:
        devices = TwoDevices(0, 600, False)
        names = [f'other{index}' for index in range(100)]
        items = make_items(names)

        devices.remote.execute(PlayQueueCommand(Queue.from_items(items, source=Source.playlist('fake:2'))))
        devices.deliver_all()

        assert get_ids(devices.player.queue) == names


class TestEditWindow:
    def test_edit_keeps_borders(self) -> None:
        window = make_window(make_queue(600, 300))
        full = window.source_items
        edited = Queue.from_items([*full[:300], *make_items(['new']), *full[300:]], current_index=320)

        result = edit_window(edited, window)

        assert result is not None
        assert get_ids(result.queue) == [*get_ids(window.queue)[:75], 'new', *get_ids(window.queue)[75:]]

    def test_hidden_current_needs_new_window(self) -> None:
        queue = make_queue(600, 300)
        window = make_window(queue)

        assert edit_window(Queue.from_items(queue.items, current_index=10), window) is None

    def test_other_queue_needs_new_window(self) -> None:
        assert edit_window(make_queue(600, 300), make_window(make_queue(600, 300))) is None

    def test_shuffled_queue_is_cut_from_current(self) -> None:
        source = queue_ops.set_shuffle(make_queue(260, 0), enabled=True, rng=make_rng(1))
        assert source.shuffle is not None
        queue = replace(source, current_index=source.shuffle[30])
        window = make_window(queue, 260)

        result = edit_window(queue, window)

        assert result is not None
        assert set(result.indices) == set(source.shuffle[30:WINDOW_LIMIT])


def test_repeated_tracks_are_not_mixed() -> None:
    devices = TwoDevices(0, 600, False)
    hidden = devices.player.queue.items[-1].id
    shown = devices.remote.queue.items[0].id

    for name in (hidden, shown):
        devices.remote.execute(AddTracksCommand((QueueItem(id=name),)))
        devices.deliver_all()

    names = get_ids(devices.player.queue)
    assert (names.count(hidden), names.count(shown), len(names)) == (2, 2, 602)


@pytest.mark.parametrize('is_shuffled', [False, True])
@pytest.mark.parametrize('size', [100, 170, 600])
def test_own_addition_is_removed_before_answer(size: int, is_shuffled: bool) -> None:
    devices = TwoDevices(1, size, is_shuffled, loss=0)
    names = get_ids(devices.player.queue)
    index = devices.remote.queue.current_index + 1

    devices.remote.execute(AddTracksCommand(tuple(make_items(['new', 'kept'])), at=index))
    devices.deliver_all()
    devices.remote.execute(RemoveItemsCommand((get_ids(devices.remote.queue).index('new'),)))
    devices.deliver_all()

    assert sorted(get_ids(devices.player.queue)) == sorted([*names, 'kept'])


@pytest.mark.parametrize('is_shuffled', [False, True])
def test_own_addition_cut_by_limit_is_kept(is_shuffled: bool) -> None:
    devices = TwoDevices(1, 600, is_shuffled, loss=0)
    names = get_ids(devices.player.queue)
    index = devices.remote.queue.current_index + 1
    added = [f'new{number}' for number in range(90)]

    devices.remote.execute(AddTracksCommand(tuple(make_items(added[:45]))))
    devices.deliver_all()
    devices.remote.execute(AddTracksCommand(tuple(make_items(added[45:])), at=index))
    devices.deliver_all()
    shown = {item.playable_id for item in devices.shared.state.player_state.player_queue.playable_list}
    devices.remote.execute(RemoveItemsCommand((get_ids(devices.remote.queue).index('new50'),)))
    devices.deliver_all()

    assert not shown.issuperset(added)
    assert sorted(get_ids(devices.player.queue)) == sorted([*names, *(name for name in added if name != 'new50')])


@pytest.mark.parametrize('is_shuffled', [False, True])
def test_player_state_between_addition_and_removal(is_shuffled: bool) -> None:
    devices = TwoDevices(1, 600, is_shuffled, loss=0)
    names = get_ids(devices.player.queue)
    index = devices.remote.queue.current_index + 1

    devices.remote.execute(AddTracksCommand((QueueItem(id='new'),), at=index))
    devices.receive(devices.player)
    devices.player.execute(AddTracksCommand((QueueItem(id='own'),)))
    devices.deliver_all()
    devices.remote.execute(RemoveItemsCommand((get_ids(devices.remote.queue).index('new'),)))
    devices.deliver_all()

    assert sorted(get_ids(devices.player.queue)) == sorted([*names, 'own'])


@pytest.mark.parametrize('is_shuffled', [False, True])
def test_edit_of_other_remote_keeps_unseen_addition(is_shuffled: bool) -> None:
    devices = TwoDevices(1, 600, is_shuffled, loss=0)
    other = Device('fakesecond01', devices)
    devices.devices.append(other)
    devices.broadcast()
    devices.deliver_all()
    names = get_ids(devices.player.queue)
    removed = other.queue.items[0].id

    devices.remote.execute(AddTracksCommand(tuple(make_items(['new', 'kept']))))
    devices.receive(devices.player)
    other.execute(RemoveItemsCommand((0,)))
    devices.receive(devices.player)
    assert sorted(get_ids(devices.player.queue)) == sorted({*names, 'new', 'kept'} - {removed})

    devices.remote.execute(RemoveItemsCommand((get_ids(devices.remote.queue).index('new'),)))
    devices.receive(devices.player)

    assert set(get_ids(devices.player.queue)) - {removed} == {*names, 'kept'} - {removed}


def test_two_edits_from_one_state() -> None:
    devices = TwoDevices(0, 600, False)

    devices.remote.execute(AddTracksCommand((QueueItem(id='first'),)))
    devices.receive(devices.player)
    devices.player.execute(AddTracksCommand((QueueItem(id='own'),), at=0))
    devices.remote.execute(AddTracksCommand((QueueItem(id='second'),)))
    devices.deliver_all()

    names = get_ids(devices.player.queue)
    assert [names.count(name) for name in ('first', 'own', 'second')] == [1, 1, 1]
    assert len(names) == 603


def test_removal_from_remote_is_applied() -> None:
    devices = TwoDevices(0, 600, False)
    removed = devices.remote.queue.items[0].id

    devices.remote.execute(RemoveItemsCommand((0,)))
    devices.deliver_all()

    assert removed not in get_ids(devices.player.queue)
    assert len(devices.player.queue.items) == 599


class TestLinkedVersion:
    def test_link_points_to_base(self) -> None:
        base = StateVersion(id='123456789000000042', device_id='player', timestamp_ms=1)
        version = StateVersion(id='987654321111111111', device_id='remote', timestamp_ms=2)

        linked = link_version(version, base.id)

        assert linked == StateVersion(id='42111111111', device_id='remote', timestamp_ms=2)
        assert is_linked_version(linked, base.id)
        assert not is_linked_version(version, base.id)

    @pytest.mark.parametrize(('version_id', 'base_id'), [('', '1'), ('1', ''), ('a-b', '1'), ('1', 'a-b'), ('7', '0')])
    def test_unknown_numbers_are_not_linked(self, version_id: str, base_id: str) -> None:
        version = StateVersion(id=version_id)

        assert link_version(version, base_id) == version
        assert not is_linked_version(version, base_id)

    def test_numbers_are_unique_and_fit_int64(self) -> None:
        linker = VersionLinker()
        base = StateVersion(id=str(10**18 - 1))

        numbers = [int(linker.link(self.make_version(), base.id).id) for _ in range(100_000)]

        assert len(set(numbers)) == len(numbers)
        assert all(0 < number < 10**18 for number in numbers)
        assert all(is_linked_version(StateVersion(id=str(number)), base.id) for number in numbers)

    def test_number_after_the_largest_is_the_smallest(self) -> None:
        linker = VersionLinker()

        first = linker.link(StateVersion(id='999999999'), '5')
        second = linker.link(StateVersion(id='999999999'), '5')

        assert (first.id, second.id) == ('5999999999', '5000000000')

    def test_revision_of_v2_is_not_changed(self) -> None:
        version = StateVersion(id=messages.generate_request_id(), device_id='remote', timestamp_ms=1)

        assert VersionLinker().link(version, messages.generate_request_id()) == version

    @pytest.mark.parametrize('is_same_base', [True, False])
    def test_accidental_link_changes_nothing(self, is_same_base: bool) -> None:
        base = StateVersion(id='123456789000000042')
        queue = replace(make_queue(600, 300), version=base)
        window = make_window(queue)
        names = [*get_ids(window.queue), 'new'] if is_same_base else [f'other{index}' for index in range(150)]
        incoming = Queue.from_items(make_items(names), source=Source.playlist('fake:1'), current_index=75)
        foreign = replace(incoming, version=StateVersion(id='777', device_id='other'))
        linked = replace(incoming, version=link_version(foreign.version, base.id))

        expected, _ = merge_window(queue, window, foreign)
        result, _ = merge_window(queue, window, linked)

        assert is_linked_version(linked.version, base.id)
        assert get_ids(result) == get_ids(expected)
        assert result.current_index == expected.current_index

    def make_version(self) -> StateVersion:
        return StateVersion(id=str(messages.new_version('remote', 1).version), device_id='remote', timestamp_ms=1)


class TestHiddenPlace:
    """Пульт хранит полную очередь, а активное устройство показывает только окно."""

    @pytest.fixture
    def devices(self) -> TwoDevices:
        devices = TwoDevices(0, 600, False)
        devices.remote.execute(PlayQueueCommand(make_queue(600, 300)))
        devices.deliver_all()

        return devices

    @pytest.mark.parametrize(
        'command',
        [
            RemoveItemsCommand((5,)),
            MoveItemCommand(300, 5),
            MoveItemCommand(5, 300),
            AddTracksCommand((QueueItem(id='new'),), at=5),
        ],
    )
    def test_hidden_edit_is_an_error(self, devices: TwoDevices, command: Command) -> None:
        queue = devices.remote.queue
        sent_count = devices.remote.sent_count

        with pytest.raises(YnisonQueueBoundaryError, match='не видит'):
            devices.remote.execute(command)

        assert devices.remote.queue == queue
        assert devices.remote.sent_count == sent_count

    def test_hidden_track_can_be_played(self, devices: TwoDevices) -> None:
        devices.remote.execute(PlayIndexCommand(5))

        current = devices.remote.queue.current_item
        assert current is not None
        assert current.id == 't5'
        assert 't5' in {item.playable_id for item in devices.shared.state.player_state.player_queue.playable_list}
