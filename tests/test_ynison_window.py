import random
from collections import Counter
from dataclasses import replace
from typing import Callable, List, Optional, Sequence, Set, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.window import WINDOW_SIZE, QueueWindow, make_window, merge_window
from yandex_music.ynison.playback import Queue, QueueItem, Source, WaveSession

from .ynison_session_harness import make_rng

SOURCE = Source.playlist('fake:1')
LARGEST_WINDOW = 200


def make_items(names: Sequence[object]) -> Tuple[QueueItem, ...]:
    return tuple(QueueItem(id=str(name), duration_ms=1000) for name in names)


def make_long_queue(
    names: Sequence[object], current: int = 0, rng: Optional[random.Random] = None, position: int = 0
) -> Queue:
    """Собирает очередь. С `rng` перемешивает её и ставит текущим трек с места `position` порядка."""
    queue = Queue.from_items(make_items(names), source=SOURCE, current_index=current)

    if rng is None:
        return queue

    queue = queue_ops.set_shuffle(queue, enabled=True, rng=rng)
    return queue_ops.select(queue, queue_ops.get_play_order(queue)[position])


def get_ids(queue: Queue) -> List[str]:
    return [item.id for item in queue.items]


def get_play_ids(queue: Queue) -> List[str]:
    return [queue.items[index].id for index in queue_ops.get_play_order(queue)]


def get_upcoming_ids(queue: Queue) -> List[str]:
    order = queue_ops.get_play_order(queue)

    return [queue.items[index].id for index in order[order.index(queue.current_index) + 1 :]]


def check_merged(merged: Queue, window: QueueWindow, incoming: Queue) -> None:
    size = len(merged.items)
    visible = [merged.items[index].id for index in window.indices]

    assert merged.current_item == incoming.current_item
    assert merged.live_index == size
    assert (merged.shuffle is None) == (incoming.shuffle is None)
    assert merged.shuffle is None or sorted(merged.shuffle) == list(range(size))
    assert visible == get_ids(incoming)
    assert list(window.indices) == sorted(set(window.indices))


class TestSameQueueFromAnotherPlace:
    """Пульт запустил ту же очередь с другого места и прислал своё окно."""

    @pytest.mark.parametrize('current', [0, 51, 101, 180, 400, 950, 999])
    @pytest.mark.parametrize('played', [50, 500, 999])
    def test_nothing_is_lost(self, played: int, current: int) -> None:
        queue = make_long_queue(range(1000), played)
        incoming = make_window(make_long_queue(range(1000), current)).queue
        merged, window = merge_window(queue, make_window(queue), incoming)

        check_merged(merged, window, incoming)
        assert get_ids(merged) == get_ids(queue)
        assert merged.current_index == current

    @pytest.mark.parametrize('size', [300, 1000])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_new_shuffle(self, size: int, is_shuffled: bool) -> None:
        queue = make_long_queue(range(size), rng=make_rng(1) if is_shuffled else None)
        incoming = make_window(make_long_queue(range(size), current=size // 2, rng=make_rng(2))).queue
        merged, window = merge_window(queue, make_window(queue), incoming)

        check_merged(merged, window, incoming)
        assert get_ids(merged) == get_ids(queue)
        assert get_play_ids(merged)[: len(incoming.items)] == get_play_ids(incoming)
        assert len(get_upcoming_ids(merged)) == size - 1

    def test_duration_is_kept(self) -> None:
        queue = make_long_queue(range(1000), 500)
        window = make_window(queue)
        bare = replace(window.queue, items=tuple(replace(item, duration_ms=0) for item in window.queue.items))
        merged, _ = merge_window(queue, window, queue_ops.remove(bare, (3,)))

        assert {item.duration_ms for item in merged.items} == {1000}


class TestShuffledEdit:
    def test_added_track_plays_next(self) -> None:
        queue = make_long_queue(range(1000), rng=make_rng(3), position=500)
        window = make_window(queue)
        incoming = queue_ops.insert(window.queue, make_items(['new']), window.queue.current_index + 1)
        merged, merged_window = merge_window(queue, window, incoming)

        check_merged(merged, merged_window, incoming)
        assert [item for item in get_ids(merged) if item != 'new'] == get_ids(queue)
        assert get_upcoming_ids(merged) == ['new', *get_upcoming_ids(queue)]

    def test_disabled_shuffle_restores_order(self) -> None:
        queue = make_long_queue(range(1000), rng=make_rng(3), position=500)
        window = make_window(queue)
        merged, _ = merge_window(queue, window, replace(window.queue, shuffle=None))

        assert merged.shuffle is None
        assert get_ids(merged) == get_ids(queue)
        assert merged.current_item == queue.current_item


class TestOtherQueue:
    @pytest.mark.parametrize(
        'incoming',
        [
            make_long_queue(['a', 'b']),
            make_long_queue(['700']),
            make_long_queue([*range(400, 480), *(f'x{index}' for index in range(120))]),
            make_window(make_long_queue([f'x{index}' for index in range(1000)], 300)).queue,
        ],
        ids=['short', 'known_track', 'partly_known', 'long'],
    )
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_replaces_everything(self, incoming: Queue, is_shuffled: bool) -> None:
        queue = make_long_queue(range(1000), 500, rng=make_rng(1) if is_shuffled else None)
        merged, window = merge_window(queue, make_window(queue), incoming)

        assert merged == incoming
        assert window == QueueWindow(incoming, tuple(range(len(incoming.items))))

    def test_part_of_queue_from_another_source(self) -> None:
        queue = make_long_queue(range(1000), 50)
        album = replace(make_long_queue(range(0, 1000, 5)), source=Source.album('9'))
        merged, _ = merge_window(queue, make_window(queue), album)

        assert merged == album


class TestRace:
    """Правка пульта относится к прежнему окну: своё новое он ещё не видел."""

    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('step', [1, 30, 150])
    def test_edit_of_previous_window(self, step: int, is_shuffled: bool) -> None:
        queue = make_long_queue(range(1000), 500, rng=make_rng(5) if is_shuffled else None, position=500)
        seen = make_window(queue).queue
        order = queue_ops.get_play_order(queue)
        moved = queue_ops.select(queue, order[order.index(queue.current_index) + step])
        removed = seen.items[60]
        incoming = queue_ops.insert(queue_ops.remove(seen, (60,)), make_items(['new']), 90)
        merged, window = merge_window(moved, make_window(moved), incoming)

        check_merged(merged, window, incoming)
        assert Counter(get_ids(merged)) == Counter({*get_ids(queue), 'new'} - {removed.id})
        assert [item for item in get_ids(merged) if item != 'new'] == [
            item for item in get_ids(queue) if item != removed.id
        ]

    def test_queue_was_edited_after_sending(self) -> None:
        queue = make_long_queue(range(1000), 500)
        window = make_window(queue)
        edited = queue_ops.insert(queue, make_items(['own']), 0)
        incoming = queue_ops.select(window.queue, 120)
        merged, merged_window = merge_window(edited, window, incoming)

        check_merged(merged, merged_window, incoming)
        assert get_ids(merged) == get_ids(edited)


class TestWave:
    @pytest.mark.parametrize(('current', 'live'), [(0, 0), (0, 950), (500, 500), (500, 550), (850, 950), (999, 999)])
    def test_reached_track_is_kept(self, current: int, live: int) -> None:
        queue = replace(make_long_queue(range(1000), current), wave=WaveSession('fake'), live_index=live)
        window = make_window(queue)
        merged, _ = merge_window(queue, window, window.queue)
        appended, _ = merge_window(queue, window, queue_ops.insert(window.queue, make_items(['new'])))

        assert merged.live_index == live
        assert appended.items[appended.live_index].id == str(live)

    def test_reached_track_is_kept_after_two_edits(self) -> None:
        queue = replace(make_long_queue(range(600), 100), wave=WaveSession('fake'), live_index=500)
        window = make_window(queue)
        first = add_last(window.queue, ['new'])
        merged, window = merge_window(queue, window, first)
        merged, window = merge_window(merged, window, queue_ops.remove(first, (5,)))
        assert merged.items[merged.live_index].id == '500'

        merged, _ = merge_window(merged, window, queue_ops.remove(window.queue, (WINDOW_SIZE - 2,)))
        assert merged.items[merged.live_index].id == '500'

    def test_restarted_from_beginning(self) -> None:
        queue = replace(make_long_queue(range(1000), 50), wave=WaveSession('fake'), live_index=950)
        window = make_window(queue)
        incoming = replace(window.queue, current_index=0, live_index=0)
        merged, _ = merge_window(queue, window, incoming)

        assert merged.live_index == 0


def cut_to_largest(queue: Queue) -> Queue:
    """Обрезает очередь до наибольшего окна вокруг текущего трека, при перемешивании начиная с него."""
    size = len(queue.items)
    current = queue.current_index
    if size <= LARGEST_WINDOW:
        return queue

    if queue.shuffle is not None:
        order = queue.shuffle[queue.shuffle.index(current) : LARGEST_WINDOW]
        indices = sorted(order)
        shuffle = tuple(indices.index(index) for index in order)
        items = tuple(queue.items[index] for index in indices)
        return replace(queue, items=items, current_index=indices.index(current), live_index=len(items), shuffle=shuffle)

    start = min(max(0, current - 100), size - LARGEST_WINDOW)
    items = queue.items[start : start + LARGEST_WINDOW]
    live_index = min(max(0, queue.live_index - start), len(items)) if queue.wave is not None else len(items)

    return replace(queue, items=items, current_index=current - start, live_index=live_index)


def add_next(queue: Queue, names: Sequence[object]) -> Queue:
    return queue_ops.insert(queue, make_items(names), queue.current_index + 1)


def add_last(queue: Queue, names: Sequence[object]) -> Queue:
    return queue_ops.insert(queue, make_items(names))


class TestLargestWindow:
    """Другое устройство отправляет не больше 200 треков, а при shuffle не отправляет уже сыгранные."""

    @pytest.mark.parametrize('add', [add_next, add_last])
    @pytest.mark.parametrize('position', [0, 10, 60, 99, 100, 300, 520, 599])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_one_track(self, is_shuffled: bool, position: int, add: Callable[..., Queue]) -> None:
        queue = make_long_queue(range(600), position, rng=make_rng(1) if is_shuffled else None, position=position)
        window = make_window(queue)
        incoming = cut_to_largest(add(window.queue, ['new']))
        merged, merged_window = merge_window(queue, window, incoming)

        check_merged(merged, merged_window, incoming)
        assert sorted(get_ids(merged)) == sorted([*get_ids(queue), 'new'])

    @pytest.mark.parametrize('size', [WINDOW_SIZE, LARGEST_WINDOW])
    @pytest.mark.parametrize('count', [1, 60, 120])
    @pytest.mark.parametrize('position', [0, 60, 99, 100, 300, 599])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_next_tracks(self, is_shuffled: bool, position: int, count: int, size: int) -> None:
        queue = make_long_queue(range(600), position, rng=make_rng(1) if is_shuffled else None, position=position)
        window = make_window(queue, size)
        incoming = cut_to_largest(add_next(window.queue, [f'new{index}' for index in range(count)]))
        merged, merged_window = merge_window(queue, window, incoming)
        added = [name for name in get_ids(incoming) if name.startswith('new')]

        check_merged(merged, merged_window, incoming)
        assert get_ids(merged) == get_ids(add_next(queue, added))
        assert get_play_ids(merged) == get_play_ids(add_next(queue, added))

    @pytest.mark.parametrize(('position', 'size'), [(0, 200), (60, 200), (100, 200), (300, 200), (599, WINDOW_SIZE)])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_several_edits(self, is_shuffled: bool, position: int, size: int) -> None:
        queue = make_long_queue(range(600), position, rng=make_rng(1) if is_shuffled else None, position=position)
        window = make_window(queue, size)
        other = window.queue
        merged = queue

        for step in range(5):
            other = add_next(other, [f'new{step}'])
            merged, window = merge_window(merged, window, cut_to_largest(other))

        assert sorted(get_ids(merged)) == sorted([*get_ids(queue), *(f'new{step}' for step in range(5))])
        assert get_play_ids(merged) == get_play_ids(add_next(queue, [f'new{step}' for step in reversed(range(5))]))

    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_whole_queue_was_visible(self, is_shuffled: bool) -> None:
        queue = make_long_queue(range(140), 100, rng=make_rng(1) if is_shuffled else None, position=100)
        names = [f'new{index}' for index in range(80)]
        incoming = cut_to_largest(add_next(queue, names))
        merged, window = merge_window(queue, make_window(queue), incoming)

        check_merged(merged, window, incoming)
        assert set(get_ids(queue)) <= set(get_ids(merged))

    @pytest.mark.parametrize('removed', [0, 1, 80, 198, 199])
    def test_removal_is_not_a_cut(self, removed: int) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue, LARGEST_WINDOW)
        merged, _ = merge_window(queue, window, queue_ops.remove(window.queue, (removed,)))

        assert set(get_ids(queue)) - set(get_ids(merged)) == {window.queue.items[removed].id}


class TestRestartOnOtherDevice:
    """Другое устройство запустило ту же очередь и прислало свои 200 треков вокруг выбранного."""

    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('current', [0, 20, 300, 590, 599])
    @pytest.mark.parametrize('shift', [-100, -26, -25, -1, 0, 1, 25, 26, 100])
    def test_size_is_kept(self, shift: int, current: int, is_shuffled: bool) -> None:
        queue = make_long_queue(range(600), current, rng=make_rng(1) if is_shuffled else None, position=current)
        chosen = min(max(0, queue.current_index + shift), 599)
        incoming = cut_to_largest(make_long_queue(range(600), chosen))
        merged, window = merge_window(queue, make_window(queue), incoming)

        check_merged(merged, window, incoming)
        assert get_ids(merged) == get_ids(queue)
        assert merged.current_index == chosen

    @pytest.mark.parametrize('size', [151, 170, 200, 201])
    @pytest.mark.parametrize('current', [0, 75, 150])
    def test_short_queue(self, current: int, size: int) -> None:
        queue = make_long_queue(range(size), current)
        incoming = cut_to_largest(make_long_queue(range(size), size // 2))
        merged, _ = merge_window(queue, make_window(queue), incoming)

        assert get_ids(merged) == get_ids(queue)

    @pytest.mark.parametrize('seed', range(5))
    def test_repeated_tracks(self, seed: int) -> None:
        rng = make_rng(seed)
        names = [rng.randrange(120) for _ in range(600)]
        queue = make_long_queue(names, 300)
        incoming = cut_to_largest(make_long_queue(names, 310))
        merged, _ = merge_window(queue, make_window(queue), incoming)

        assert get_ids(merged) == get_ids(queue)

    @pytest.mark.parametrize('count', [2, 12, 49, 60])
    @pytest.mark.parametrize('start', [0, 200])
    @pytest.mark.parametrize('add', [add_next, add_last])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_hidden_tracks_are_added(
        self, is_shuffled: bool, add: Callable[..., Queue], start: int, count: int
    ) -> None:
        queue = make_long_queue(range(600), 200, rng=make_rng(1) if is_shuffled else None, position=200)
        window = make_window(queue)
        hidden = [name for name in get_ids(queue) if name not in set(get_ids(window.queue))]
        names = hidden[start : start + count]
        incoming = cut_to_largest(add(window.queue, names))
        merged, _ = merge_window(queue, window, incoming)

        received = set(names) & set(get_ids(incoming))
        assert Counter(get_ids(merged)) == Counter([*get_ids(queue), *received])

    @pytest.mark.parametrize('add', [add_next, add_last])
    def test_following_hidden_tracks_are_added(self, add: Callable[..., Queue]) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue)
        names = range(window.indices[-1] + 1, window.indices[-1] + 13)
        merged, _ = merge_window(queue, window, add(window.queue, names))

        assert len(merged.items) == 612

    def test_other_window_after_removable_additions(self) -> None:
        queue = make_long_queue(range(171), 75)
        window = make_window(queue)
        merged, window = merge_window(queue, window, add_next(window.queue, ['a', 'b', 'c']))
        incoming = make_window(queue_ops.select(merged, 90)).queue
        merged, _ = merge_window(merged, window, incoming)

        assert len(merged.items) == 174

    @pytest.mark.parametrize('hidden', [0, 224, 375, 376, 599])
    @pytest.mark.parametrize('add', [add_next, add_last])
    def test_hidden_track_is_added_once(self, add: Callable[..., Queue], hidden: int) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue)
        merged, _ = merge_window(queue, window, add(window.queue, [hidden]))

        assert Counter(get_ids(merged)) == Counter([*get_ids(queue), str(hidden)])

    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('seed', range(10))
    def test_size_changes_only_by_edits(self, seed: int, is_shuffled: bool) -> None:
        rng = make_rng(seed)
        size = rng.choice([201, 300, 600])
        queue = make_long_queue(range(size), size // 2, rng=rng if is_shuffled else None, position=size // 2)
        window = make_window(queue)

        for step in range(30):
            expected = Counter(get_ids(queue))
            incoming = window.queue
            action = rng.choice(['restart', 'select', 'own', 'add', 'remove'])

            if action == 'restart':
                chosen = replace(queue, shuffle=None, current_index=rng.randrange(len(queue.items)))
                incoming = cut_to_largest(chosen)
            elif action == 'select':
                incoming = queue_ops.select(incoming, rng.randrange(len(incoming.items)))
            elif action == 'own':
                queue = queue_ops.select(queue, rng.randrange(len(queue.items)))
                window = make_window(queue).follow(window)
                incoming = window.queue
            elif action == 'add':
                incoming = cut_to_largest(add_next(incoming, [f'new{step}']))
                expected[f'new{step}'] += 1
            else:
                removed = rng.choice([index for index in range(len(incoming.items)) if index != incoming.current_index])
                expected[incoming.items[removed].id] -= 1
                incoming = queue_ops.remove(incoming, (removed,))

            queue, window = merge_window(queue, window, incoming)

            check_merged(queue, window, incoming)
            assert Counter(get_ids(queue)) == +expected


class TestHistory:
    @pytest.mark.parametrize('size', [WINDOW_SIZE, LARGEST_WINDOW])
    @pytest.mark.parametrize('steps', [1, 7])
    @pytest.mark.parametrize('place', [0, 70, -1])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_removal_on_old_window(self, is_shuffled: bool, place: int, steps: int, size: int) -> None:
        queue = make_long_queue(range(600), 300, rng=make_rng(1) if is_shuffled else None, position=300)
        window = make_window(queue, size)
        seen = window.queue
        removed = seen.items[place]

        for _ in range(steps):
            index = queue_ops.find_neighbour(queue, 1)
            assert index is not None
            queue = queue_ops.select(queue, index)
            window = make_window(queue, size).follow(window)

        incoming = queue_ops.remove(seen, (range(size)[place],))
        merged, merged_window = merge_window(queue, window, incoming)

        check_merged(merged, merged_window, incoming)
        assert set(get_ids(queue)) - set(get_ids(merged)) == {removed.id}
        assert len(merged.items) == 599

    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_several_edits_on_old_window(self, is_shuffled: bool) -> None:
        queue = make_long_queue(range(600), 300, rng=make_rng(1) if is_shuffled else None, position=300)
        window = make_window(queue)
        seen = window.queue
        removed: Set[str] = set()
        index = queue_ops.find_neighbour(queue, 1)
        assert index is not None
        queue = merged = queue_ops.select(queue, index)
        window = make_window(queue).follow(window)

        for place in (0, len(seen.items) - 2, 0):
            removed.add(seen.items[place].id)
            seen = queue_ops.remove(seen, (place,))
            merged, window = merge_window(merged, window, seen)

        assert set(get_ids(queue)) - set(get_ids(merged)) == removed
        assert len(merged.items) == 597

    @pytest.mark.parametrize('count', [1, 20])
    @pytest.mark.parametrize('add', [add_next, add_last])
    def test_added_tracks_are_removed_again(self, add: Callable[..., Queue], count: int) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue)
        seen = window.queue
        merged, window = merge_window(queue, window, add(seen, [f'new{index}' for index in range(count)]))
        assert len(merged.items) == 600 + count

        merged, _ = merge_window(merged, window, seen)
        assert get_ids(merged) == get_ids(queue)

    def test_history_of_replaced_queue_is_dropped(self) -> None:
        window = make_window(make_long_queue(range(600), 300))
        restarted = make_window(make_long_queue(range(600)))

        assert restarted.follow(window).views == ()

    def test_repeated_track_after_current(self) -> None:
        queue = make_long_queue(['a', 'b', 'c', 'b', 'd', *range(300)], 1)
        window = make_window(queue)
        merged, window = merge_window(queue, window, add_last(window.queue, ['e', 'f']))
        merged, _ = merge_window(merged, window, add_next(window.queue, ['c', 'b']))

        assert Counter(get_ids(merged)) == Counter([*get_ids(queue), 'c', 'b', 'e', 'f'])

    def test_old_edit_keeps_new_tracks(self) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue)
        seen = window.queue
        queue = add_next(queue, ['own'])
        window = make_window(queue).follow(window)
        merged, _ = merge_window(queue, window, queue_ops.remove(seen, (0,)))

        assert set(get_ids(queue)) - set(get_ids(merged)) == {seen.items[0].id}


class TestSource:
    @pytest.mark.parametrize('names', [range(200), range(150), [*range(225, 325), *(f'x{i}' for i in range(100))]])
    def test_other_source_replaces_queue(self, names: Sequence[object]) -> None:
        queue = make_long_queue(range(600), 300)
        incoming = replace(make_long_queue(names), source=Source.album('9'))
        merged, _ = merge_window(queue, make_window(queue), incoming)

        assert merged == incoming

    def test_other_source_with_same_tracks_replaces_queue(self) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue)
        incoming = replace(window.queue, items=window.queue.items[::-1], source=Source.playlist('fake:2'))
        merged, _ = merge_window(queue, window, incoming)

        assert merged == incoming

    @pytest.mark.parametrize('source', [None, Source.playlist(''), Source.playlist('fake-uuid')])
    def test_lost_source_is_an_edit(self, source: Optional[Source]) -> None:
        queue = make_long_queue(range(600), 300)
        window = make_window(queue)
        incoming = replace(add_next(window.queue, ['new']), source=source)
        merged, _ = merge_window(queue, window, incoming)

        assert len(merged.items) == 601

    def test_cloned_wave_session_is_an_edit(self) -> None:
        queue = replace(make_long_queue(range(600), 300), wave=WaveSession('fake'), live_index=300)
        queue = replace(queue, source=Source.wave(('user:onyourwave',)))
        window = make_window(queue)
        incoming = replace(add_next(window.queue, ['new']), wave=WaveSession('fake-clone'))
        merged, _ = merge_window(queue, window, incoming)

        assert len(merged.items) == 601

    @pytest.mark.parametrize('count', [70, 80, 120, 149])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_large_removal_is_an_edit(self, count: int, is_shuffled: bool) -> None:
        queue = make_long_queue(range(600), 300, rng=make_rng(1) if is_shuffled else None, position=300)
        window = make_window(queue)
        kept = window.queue.current_index
        removed = [index for index in range(WINDOW_SIZE) if index != kept][:count]
        incoming = queue_ops.remove(window.queue, removed)
        merged, _ = merge_window(queue, window, incoming)

        assert len(merged.items) == 600 - count
        assert merged.current_item == queue.current_item


class RemoteModel:
    """Применяет правку пульта и к окну, и напрямую к полной очереди без окна."""

    def __init__(self, queue: Queue, window: QueueWindow, rng: random.Random, step: int) -> None:
        self.queue = queue
        self.window = window
        self.rng = rng
        self.items = make_items([f'n{step}a', f'n{step}b'][: rng.randint(1, 2)])

    def edit(self) -> Tuple[Queue, List[str], List[str]]:
        """Возвращает окно после правки, ожидаемый исходный порядок и порядок воспроизведения."""
        return self.rng.choice([self._insert, self._insert_next, self._remove, self._move, self._select])()

    def _insert(self) -> Tuple[Queue, List[str], List[str]]:
        return self._insert_at(self.rng.randint(0, len(self.window.queue.items)))

    def _insert_next(self) -> Tuple[Queue, List[str], List[str]]:
        return self._insert_at(self.window.queue.current_index + 1)

    def _insert_at(self, at: int) -> Tuple[Queue, List[str], List[str]]:
        seen = self.window.queue
        indices = self.window.indices
        position = indices[at - 1] + 1 if at > 0 else indices[0]
        ids = get_ids(self.queue)
        names = [item.id for item in self.items]
        ids[position:position] = names

        if seen.shuffle is None:
            return queue_ops.insert(seen, self.items, at), ids, ids

        play_ids = get_play_ids(self.queue)
        is_next = at == seen.current_index + 1
        previous = self.queue.current_index if is_next else indices[seen.shuffle[-1]]
        play_position = queue_ops.get_play_order(self.queue).index(previous) + 1
        play_ids[play_position:play_position] = names

        return queue_ops.insert(seen, self.items, at), ids, play_ids

    def _remove(self) -> Tuple[Queue, List[str], List[str]]:
        removed = self.rng.sample(range(len(self.window.indices)), self.rng.randint(1, 5))
        expected = queue_ops.remove(self.queue, [self.window.indices[index] for index in removed])

        return queue_ops.remove(self.window.queue, removed), get_ids(expected), get_play_ids(expected)

    def _move(self) -> Tuple[Queue, List[str], List[str]]:
        size = len(self.window.indices)
        source, target = self.rng.randrange(size), self.rng.randrange(size)
        incoming = queue_ops.move(self.window.queue, source, target)
        if source == target:
            return incoming, get_ids(self.queue), get_play_ids(self.queue)

        moved = self.window.indices[source]
        others = [index for index in self.window.indices if index != moved]
        previous = others[target - 1] if target > 0 else None
        order = [index for index in range(len(self.queue.items)) if index != moved]
        position = order.index(previous) + 1 if previous is not None else order.index(others[0])
        order.insert(position, moved)
        ids = [self.queue.items[index].id for index in order]

        return incoming, ids, get_play_ids(self.queue) if incoming.shuffle is not None else ids

    def _select(self) -> Tuple[Queue, List[str], List[str]]:
        incoming = queue_ops.select(self.window.queue, self.rng.randrange(len(self.window.indices)))

        return incoming, get_ids(self.queue), get_play_ids(self.queue)


class TestRandomRemoteEdits:
    @pytest.mark.parametrize('window_size', [WINDOW_SIZE, LARGEST_WINDOW])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('seed', range(8))
    def test_same_as_editing_whole_queue(self, seed: int, is_shuffled: bool, window_size: int) -> None:
        rng = make_rng(seed)
        size = rng.choice([201, 250, 399, 1000])
        position = rng.randrange(size)
        queue = make_long_queue(range(size), position, rng=rng if is_shuffled else None, position=position)
        window = make_window(queue, window_size)

        for step in range(25):
            if rng.random() < 0.3 or len(window.indices) == len(queue.items):
                queue = queue_ops.select(queue, rng.randrange(len(queue.items)))
                window = make_window(queue, window_size)

            incoming, ids, play_ids = RemoteModel(queue, window, rng, step).edit()
            queue, window = merge_window(queue, window, incoming)

            check_merged(queue, window, incoming)
            assert get_ids(queue) == ids
            assert get_play_ids(queue) == play_ids

    @pytest.mark.parametrize('window_size', [WINDOW_SIZE, LARGEST_WINDOW])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    @pytest.mark.parametrize('seed', range(8))
    def test_repeated_tracks(self, seed: int, is_shuffled: bool, window_size: int) -> None:
        rng = make_rng(seed)
        names = [rng.randrange(120) for _ in range(600)]
        position = rng.randrange(600)
        queue = make_long_queue(names, position, rng=rng if is_shuffled else None, position=position)
        window = make_window(queue, window_size)

        for step in range(25):
            incoming, ids, _ = RemoteModel(queue, window, rng, step).edit()
            queue, window = merge_window(queue, window, incoming)

            check_merged(queue, window, incoming)
            assert Counter(get_ids(queue)) == Counter(ids)
