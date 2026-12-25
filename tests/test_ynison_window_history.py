"""Команда пульта второй версии, отправленная до того, как плеер изменил очередь."""

from typing import List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonConflictError
from yandex_music.ynison._core.commands import (
    PlayIndexCommand,
    PlayQueueCommand,
    RemoveItemsCommand,
    SetShuffleCommand,
)
from yandex_music.ynison._core.window_history import WindowHistory
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import Queue, QueueItem

from .test_ynison_session_v2 import Harness
from .test_ynison_window_session import forward, get_ids, get_window
from .ynison_session_harness import make_rng
from .ynison_two_devices import TwoDevicesV2

SIZE = 600


def make_player(queue: Queue) -> Harness:
    player = Harness()
    player.run(player.session.execute(PlayQueueCommand(queue)))
    player.deliver()
    player.handler.calls.clear()

    return player


def make_unique(size: int = SIZE, current: int = 300) -> Queue:
    return Queue.from_items([QueueItem(id=str(index)) for index in range(size)], current_index=current)


def remove(*indices: int) -> v2.PlayerCommand:
    return v2.PlayerCommand(remove_from_queue=v2.RemovePlayableFromQueueCommand(indices=list(indices)))


def play(index: int) -> v2.PlayerCommand:
    return v2.PlayerCommand(play_item=v2.PlayItemCommand(index=index))


def move(source: int, target: int) -> v2.PlayerCommand:
    command = v2.MovePlayableInQueueCommand(source_index=source, destination_index=target)

    return v2.PlayerCommand(move_in_queue=command)


def add(name: str, place: Optional[int]) -> v2.PlayerCommand:
    command = v2.AddTracksToQueueCommand(tracks=[v2.Track(id=name)], insert_index=place)

    return v2.PlayerCommand(add_tracks_to_queue=command)


def get_seen(player: Harness) -> Tuple[List[QueueItem], str]:
    """Возвращает элементы последнего отправленного окна и его версию."""
    ids, _, revision = get_window(player)
    items = player.session.state.queue.items
    indices = player.session._get_window_indices(player.session.state.queue)
    seen = [items[index] for index in indices]
    assert [item.id for item in seen] == ids

    return seen, revision


def get_error_types(player: Harness) -> List[type]:
    return [type(error) for error in player.errors]


class TestOldRevision:
    """Пульт отправил несколько команд, не дождавшись нового состояния."""

    @pytest.fixture(params=[4, SIZE], ids=['whole', 'window'])
    def player(self, request: pytest.FixtureRequest) -> Harness:
        size = int(request.param)
        return make_player(make_unique(size, size // 2))

    def test_two_removals(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        before = get_ids(player.session.state.queue)
        forward(player, remove(0), revision)
        forward(player, remove(1), revision)

        assert player.errors == []
        assert get_ids(player.session.state.queue) == [item for item in before if item not in window[:2]]

    def test_repeated_removal(self, player: Harness) -> None:
        _, _, revision = get_window(player)
        forward(player, remove(0), revision)
        after = player.session.state.queue
        player.sent.clear()
        forward(player, remove(0), revision)

        assert player.errors == []
        assert player.session.state.queue.items is after.items
        assert player.sent == []

    def test_partly_repeated_removal(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        before = get_ids(player.session.state.queue)
        forward(player, remove(0), revision)
        forward(player, remove(0, 1), revision)

        assert player.errors == []
        assert get_ids(player.session.state.queue) == [item for item in before if item not in window[:2]]

    @pytest.mark.parametrize('command', [play(0), move(0, 1)], ids=['play', 'move'])
    def test_removed_item(self, player: Harness, command: v2.PlayerCommand) -> None:
        _, _, revision = get_window(player)
        forward(player, remove(0), revision)
        after = player.session.state.queue
        player.sent.clear()
        forward(player, command, revision)

        assert get_error_types(player) == [YnisonConflictError]
        assert player.session.state.queue.items is after.items
        assert [request.player_state_command is not None for request in player.sent] == [True]

    def test_play_after_removal(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        forward(player, remove(0), revision)
        forward(player, play(3), revision)

        assert player.errors == []
        assert player.handler.calls[-1][:2] == ('load', window[3])

    def test_move_after_removal(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        forward(player, remove(0), revision)
        forward(player, move(3, 1), revision)

        ids = get_ids(player.session.state.queue)
        assert player.errors == []
        assert ids.index(window[3]) == ids.index(window[1]) - 1

    def test_insert_after_removed_neighbour(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        forward(player, remove(0), revision)
        forward(player, add('new', 1), revision)

        ids = get_ids(player.session.state.queue)
        assert player.errors == []
        assert ids.index('new') == ids.index(window[1]) - 1

    def test_insert_between_removed(self, player: Harness) -> None:
        _, _, revision = get_window(player)
        forward(player, remove(0, 1), revision)
        after = player.session.state.queue
        forward(player, add('new', 1), revision)

        assert get_error_types(player) == [YnisonConflictError]
        assert player.session.state.queue.items is after.items

    def test_after_shuffle(self, player: Harness) -> None:
        window, _, revision = get_window(player)
        player.run(player.session.execute(SetShuffleCommand(enabled=True)))
        forward(player, remove(0), revision)
        forward(player, play(3), revision)

        assert player.errors == []
        assert window[0] not in get_ids(player.session.state.queue)
        assert player.handler.calls[-1][:2] == ('load', window[3])

    def test_unknown_revision(self, player: Harness) -> None:
        before = player.session.state.queue
        forward(player, remove(0), 'fake-unknown')

        assert get_error_types(player) == [YnisonConflictError]
        assert player.session.state.queue.items is before.items


class TestMovedWindow:
    def test_removal(self) -> None:
        player = make_player(make_unique())
        seen, revision = get_seen(player)
        player.run(player.session.execute(PlayIndexCommand(20)))
        forward(player, remove(0), revision)
        forward(player, remove(len(seen) - 1), revision)

        assert player.errors == []
        items = player.session.state.queue.items
        assert len(items) == SIZE - 2
        assert all(item is not seen[0] and item is not seen[-1] for item in items)


class TestNewQueue:
    """Индексы прежней очереди не относятся к новой, даже если в ней те же треки."""

    @pytest.mark.parametrize('command', [remove(0), play(0), move(0, 1), add('new', 1)])
    @pytest.mark.parametrize('is_same', [False, True])
    def test_old_index(self, command: v2.PlayerCommand, is_same: bool) -> None:
        queue = make_unique(10, 5)
        player = make_player(queue)
        _, _, revision = get_window(player)
        other = queue if is_same else Queue.from_items([QueueItem(id=f'other{index}') for index in range(10)])
        player.run(player.session.execute(PlayQueueCommand(other)))
        before = player.session.state.queue
        forward(player, command, revision)

        assert get_error_types(player) == [YnisonConflictError]
        assert player.session.state.queue.items == before.items
        assert player.session.state.queue.current_index == before.current_index


def find_gap(items: List[QueueItem], seen: List[QueueItem], slot: int) -> Optional[int]:
    """Находит место в очереди после предыдущего элемента окна, а если его нет, перед следующим."""
    for neighbour, shift in ((slot - 1, 1), (slot, 0)):
        if 0 <= neighbour < len(seen):
            for index, item in enumerate(items):
                if item is seen[neighbour]:
                    return index + shift

    return None


class RandomRemote:
    """Пульт, который шлёт команды со случайной из последних версий и знает, что должно получиться."""

    def __init__(self, player: Harness, seed: int) -> None:
        self.player = player
        self.rng = make_rng(seed)
        self.history = [get_seen(player)]

    @property
    def items(self) -> List[QueueItem]:
        return list(self.player.session.state.queue.items)

    def is_alive(self, item: QueueItem) -> bool:
        return any(other is item for other in self.items)

    def remove(self, seen: List[QueueItem], revision: str) -> List[QueueItem]:
        slots = self.rng.sample(range(len(seen)), 2)
        gone = {id(seen[slot]) for slot in slots}
        expected = [item for item in self.items if id(item) not in gone]
        forward(self.player, remove(*slots), revision)

        return expected

    def play(self, seen: List[QueueItem], revision: str) -> Optional[List[QueueItem]]:
        slot = self.rng.randrange(len(seen))
        expected = self.items if self.is_alive(seen[slot]) else None
        forward(self.player, play(slot), revision)
        assert expected is None or self.player.session.state.current_item is seen[slot]

        return expected

    def move(self, seen: List[QueueItem], revision: str) -> Optional[List[QueueItem]]:
        source, target = self.rng.sample(range(len(seen)), 2)
        item = seen[source]
        others = [other for slot, other in enumerate(seen) if slot != source]
        expected = [other for other in self.items if other is not item]
        place = find_gap(expected, others, target)
        is_possible = self.is_alive(item) and place is not None
        if place is not None:
            expected.insert(place, item)
        forward(self.player, move(source, target), revision)

        return expected if is_possible else None

    def add(self, seen: List[QueueItem], revision: str) -> Optional[List[QueueItem]]:
        before = self.items
        slot = self.rng.randrange(len(seen))
        place = find_gap(before, seen, slot)
        forward(self.player, add('new', slot), revision)
        if place is None:
            return None

        added = self.items[place]
        assert added.id == 'new'

        return [*before[:place], added, *before[place:]]

    def shuffle(self, _seen: List[QueueItem], _revision: str) -> List[QueueItem]:
        expected = self.items
        self.player.run(self.player.session.execute(SetShuffleCommand(enabled=self.rng.random() < 0.5)))

        return expected

    def select(self, _seen: List[QueueItem], _revision: str) -> List[QueueItem]:
        expected = self.items
        self.player.run(self.player.session.execute(PlayIndexCommand(self.rng.randrange(len(expected)))))

        return expected

    def step(self) -> None:
        seen, revision = self.rng.choice(self.history[-8:])
        before = self.items
        action = self.rng.choice([self.remove, self.play, self.move, self.add, self.shuffle, self.select])
        self.player.errors.clear()
        expected = action(seen, revision)

        assert get_error_types(self.player) == ([YnisonConflictError] if expected is None else [])
        assert [id(item) for item in self.items] == [
            id(item) for item in (expected if expected is not None else before)
        ]
        if self.rng.random() < 0.5:
            self.player.deliver()
            self.history.append(get_seen(self.player))


@pytest.mark.parametrize('size', [12, 260])
@pytest.mark.parametrize('is_repeated', [False, True])
@pytest.mark.parametrize('seed', range(25))
def test_random_commands(size: int, is_repeated: bool, seed: int) -> None:
    rng = make_rng(seed)
    names = [str(rng.randrange(3) if is_repeated else index) for index in range(size)]
    player = make_player(Queue.from_items([QueueItem(id=name) for name in names], current_index=size // 2))
    remote = RandomRemote(player, seed)
    for _ in range(40):
        remote.step()
        if len(remote.items) < 4:
            break


@pytest.mark.parametrize('seed', range(10))
def test_remote_removes_quickly(seed: int) -> None:
    rng = make_rng(seed)
    network = TwoDevicesV2(seed, 30, is_shuffled=False, loss=0)
    queue = Queue.from_items([QueueItem(id=str(rng.randrange(6))) for _ in range(30)], current_index=15)
    network.player.execute(PlayQueueCommand(queue))
    network.deliver_all()
    names = get_ids(network.remote.queue)
    indices = rng.sample(range(len(names)), 8)
    for index in indices:
        network.remote.execute(RemoveItemsCommand((index,)))
    network.deliver_all()
    names = [name for index, name in enumerate(names) if index not in indices]

    assert network.player.errors == []
    assert get_ids(network.player.queue) == names
    assert get_ids(network.remote.queue) == names


class TestWindowHistory:
    def test_same_object_twice(self) -> None:
        item, other = QueueItem(id='1'), QueueItem(id='2')
        history = WindowHistory()
        history.follow((item, other, item), is_same=False)
        history.add('fake-1', range(3))
        history.follow((item, other), is_same=False)

        assert history.find('fake-1') == (0, 1, None)

    def test_equal_tracks_swapped(self) -> None:
        first, second = QueueItem(id='1'), QueueItem(id='1')
        history = WindowHistory()
        history.follow((first, second), is_same=False)
        history.add('fake-1', range(2))
        history.follow((second, first), is_same=True)

        assert history.find('fake-1') == (1, 0)

    def test_recreated_item(self) -> None:
        first, second = QueueItem(id='1'), QueueItem(id='2')
        history = WindowHistory()
        history.follow((first, second), is_same=False)
        history.add('fake-1', range(2))
        history.follow((QueueItem(id='1', title='Название'), second), is_same=True)

        assert history.find('fake-1') == (0, 1)

    def test_limit(self) -> None:
        history = WindowHistory()
        history.follow((QueueItem(id='1'),), is_same=False)
        for index in range(65):
            history.add(f'fake-{index}', range(1))

        assert history.find('fake-0') is None
        assert history.find('fake-1') == (0,)
