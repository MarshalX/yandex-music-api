import random
from dataclasses import replace
from typing import Callable, List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonQueueBoundaryError, YnisonUnsupportedError
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.window import WINDOW_SIZE, make_window, merge_window
from yandex_music.ynison.playback import Queue, QueueItem, QueueType, WaveSession

from .ynison_session_harness import make_rng


def make_items(*ids: object) -> Tuple[QueueItem, ...]:
    return tuple(QueueItem(id=str(item_id)) for item_id in ids)


def make_tracks(
    size: int, current: int = 0, shuffle: Optional[Tuple[int, ...]] = None, wave: Optional[WaveSession] = None
) -> Queue:
    queue = Queue.from_items(make_items(*range(size)), current_index=current, wave=wave)

    return replace(queue, shuffle=shuffle)


def get_ids(queue: Queue) -> List[str]:
    return [item.id for item in queue.items]


def get_play_ids(queue: Queue) -> List[str]:
    return [queue.items[index].id for index in queue_ops.get_play_order(queue)]


def check_invariants(queue: Queue) -> None:
    size = len(queue.items)

    if size == 0:
        assert queue.current_index == -1
        assert queue.shuffle is None
        return

    assert 0 <= queue.current_index < size
    if queue.shuffle is not None:
        assert sorted(queue.shuffle) == list(range(size))
    if queue.wave is not None:
        assert queue.current_index <= queue.live_index < size
    else:
        assert queue.live_index == size


def edit_randomly(queue: Queue, rng: random.Random, step: int) -> Queue:
    size = len(queue.items)
    index = rng.randrange(size)
    operations: List[Callable[[], Queue]] = [
        lambda: queue_ops.insert(queue, make_items(f'a{step}', f'b{step}'), rng.randint(0, size)),
        lambda: queue_ops.remove(queue, rng.sample(range(size), rng.randint(1, min(size, 3)))),
        lambda: queue_ops.move(queue, index, rng.randrange(size)),
        lambda: queue_ops.set_shuffle(queue, rng.random() < 0.5, rng),
        lambda: queue_ops.select(queue, index),
        lambda: queue_ops.take_recommendation(queue) if queue_ops.has_recommendation(queue) else queue,
    ]

    return rng.choice(operations)()


class TestNormalize:
    @pytest.mark.parametrize(
        ('shuffle', 'expected'),
        [
            ((2, 0, 1), (2, 0, 1)),
            ((0, 1), None),
            ((0, 1, 1), None),
            ((0, 1, 3), None),
            ((0, 1, -1), None),
        ],
    )
    def test_shuffle(self, shuffle: Tuple[int, ...], expected: Optional[Tuple[int, ...]]) -> None:
        assert queue_ops.normalize(make_tracks(3, shuffle=shuffle)).shuffle == expected

    @pytest.mark.parametrize(('current', 'expected'), [(-5, -1), (-1, -1), (1, 1), (9, 2)])
    def test_current_index(self, current: int, expected: int) -> None:
        assert queue_ops.normalize(replace(make_tracks(3), current_index=current)).current_index == expected

    def test_empty(self) -> None:
        queue = queue_ops.normalize(Queue(current_index=4, live_index=7, shuffle=(1, 0)))

        assert (queue.current_index, queue.live_index, queue.shuffle) == (-1, -1, None)


class TestNavigation:
    @pytest.mark.parametrize(
        ('current', 'delta', 'wrap', 'shuffle', 'expected'),
        [
            (0, 1, False, None, 1),
            (2, 1, False, None, None),
            (2, 1, True, None, 0),
            (0, -1, False, None, None),
            (0, -1, True, None, 2),
            (2, 1, False, (2, 0, 1), 0),
            (1, 1, False, (2, 0, 1), None),
            (0, -1, False, (2, 0, 1), 2),
        ],
    )
    def test_find_neighbour(
        self, current: int, delta: int, wrap: bool, shuffle: Optional[Tuple[int, ...]], expected: Optional[int]
    ) -> None:
        assert queue_ops.find_neighbour(make_tracks(3, current, shuffle), delta, wrap) == expected

    def test_duplicates_are_told_apart_by_index(self) -> None:
        queue = Queue.from_items(make_items('a', 'b', 'a', 'c'), current_index=2)

        assert queue_ops.find_neighbour(queue, 1) == 3

    def test_take_recommendation(self) -> None:
        wave = WaveSession('fake', recommended=make_items('x', 'y'))
        queue = queue_ops.take_recommendation(make_tracks(2, current=1, shuffle=(1, 0), wave=wave))

        assert get_ids(queue) == ['0', '1', 'x']
        assert queue.shuffle == (1, 0, 2)
        assert queue.current_index == queue.live_index == 2
        assert queue.wave is not None
        assert queue.wave.recommended == make_items('y')

    def test_known_recommendations_are_skipped(self) -> None:
        queue = queue_ops.add_recommendations(
            make_tracks(1, wave=WaveSession('fake', recommended=make_items('x'))), make_items('x', 'y')
        )

        assert queue.wave is not None
        assert queue.wave.recommended == make_items('x', 'y')

    def test_queued_recommendations_are_skipped(self) -> None:
        queue = queue_ops.add_recommendations(make_tracks(2, wave=WaveSession('fake')), make_items('1', 'x'))

        assert queue.wave is not None
        assert queue.wave.recommended == make_items('x')

    @pytest.mark.parametrize('shuffle', [None, (2, 1, 0)])
    def test_played_tracks_continue_wave_only_without_new(self, shuffle: Optional[Tuple[int, ...]]) -> None:
        queue = make_tracks(3, current=1, shuffle=shuffle, wave=WaveSession('fake'))
        played, upcoming = ('0', '2') if shuffle is None else ('2', '0')

        mixed = queue_ops.add_recommendations(queue, make_items(played, '1', upcoming, 'x'))
        repeated = queue_ops.add_recommendations(queue, make_items(played, '1', upcoming))

        assert mixed.wave is not None
        assert repeated.wave is not None
        assert mixed.wave.recommended == make_items('x')
        assert repeated.wave.recommended == make_items(played)

    @pytest.mark.parametrize(
        ('names', 'is_finished', 'expected'),
        [(('1',), True, ('1',)), (('1',), False, ()), (('1', '0'), True, ('0',)), (('1', 'x'), True, ('x',))],
    )
    def test_last_track_is_repeated_only_after_the_end(
        self, names: Tuple[str, ...], is_finished: bool, expected: Tuple[str, ...]
    ) -> None:
        queue = make_tracks(2, current=1, wave=WaveSession('fake'))

        result = queue_ops.add_recommendations(queue, make_items(*names), is_finished)

        assert result.wave is not None
        assert result.wave.recommended == make_items(*expected)

    def test_inserted_track_leaves_recommendations(self) -> None:
        wave = WaveSession('fake', recommended=make_items('x', 'y'))
        queue = queue_ops.insert(make_tracks(2, wave=wave), make_items('x'), 1)

        assert get_ids(queue) == ['0', 'x', '1']
        assert queue.wave is not None
        assert queue.wave.recommended == make_items('y')

    def test_no_recommendation(self) -> None:
        with pytest.raises(YnisonQueueBoundaryError):
            _ = queue_ops.take_recommendation(make_tracks(2))


class TestEdits:
    def test_insert_keeps_current(self) -> None:
        queue = queue_ops.insert(make_tracks(3, current=1), make_items('a', 'b'), at=1)

        assert get_ids(queue) == ['0', 'a', 'b', '1', '2']
        assert queue.current_item == QueueItem(id='1')

    def test_insert_after_current_plays_next(self) -> None:
        queue = queue_ops.insert(make_tracks(3, current=0, shuffle=(2, 0, 1)), make_items('a', 'b'), at=1)

        assert get_play_ids(queue) == ['2', '0', 'a', 'b', '1']

    def test_append_with_shuffle_plays_last(self) -> None:
        queue = queue_ops.insert(make_tracks(3, current=0, shuffle=(2, 0, 1)), make_items('a'))

        assert get_play_ids(queue) == ['2', '0', '1', 'a']

    @pytest.mark.parametrize(
        ('current', 'shuffle', 'indices', 'expected'),
        [
            (2, None, (0, 1), '2'),
            (1, None, (1,), '2'),
            (3, None, (3,), '2'),
            (1, None, (1, 2, 3), '0'),
            (0, (3, 0, 2, 1), (0,), '2'),
            (1, (3, 0, 2, 1), (1, 2), '0'),
        ],
    )
    def test_remove(
        self, current: int, shuffle: Optional[Tuple[int, ...]], indices: Tuple[int, ...], expected: str
    ) -> None:
        queue = queue_ops.remove(make_tracks(4, current, shuffle), indices)

        check_invariants(queue)
        assert queue.current_item == QueueItem(id=expected)

    def test_remove_all(self) -> None:
        queue = queue_ops.remove(make_tracks(2), (0, 1))

        assert queue.type is QueueType.EMPTY
        check_invariants(queue)

    @pytest.mark.parametrize('indices', [(5,), (-1,), (0, 0)])
    def test_remove_wrong_indices(self, indices: Tuple[int, ...]) -> None:
        with pytest.raises(YnisonQueueBoundaryError):
            _ = queue_ops.remove(make_tracks(3), indices)

    @pytest.mark.parametrize(
        ('from_index', 'to_index', 'expected'),
        [(0, 2, ['1', '2', '0', '3']), (3, 0, ['3', '0', '1', '2']), (1, 1, ['0', '1', '2', '3'])],
    )
    def test_move(self, from_index: int, to_index: int, expected: List[str]) -> None:
        for current in range(4):
            queue = queue_ops.move(make_tracks(4, current), from_index, to_index)

            assert get_ids(queue) == expected
            assert queue.current_item == QueueItem(id=str(current))

    def test_shuffle_starts_with_current(self) -> None:
        queue = queue_ops.set_shuffle(make_tracks(10, current=4), enabled=True, rng=make_rng(1))

        check_invariants(queue)
        assert queue.shuffle is not None
        assert queue.shuffle[0] == 4
        assert queue_ops.set_shuffle(queue, enabled=False, rng=make_rng(1)) == make_tracks(10, current=4)

    def test_radio_is_not_editable(self) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = queue_ops.remove(replace(make_tracks(2), type=QueueType.GENERATIVE), (0,))


class TestRandomSequences:
    @pytest.mark.parametrize('seed', range(40))
    def test_invariants(self, seed: int) -> None:
        rng = make_rng(seed)
        wave = WaveSession('fake', recommended=make_items(*range(1000, 1040))) if seed % 2 == 0 else None
        queue = make_tracks(6, current=2, wave=wave)

        for step in range(150):
            if len(queue.items) == 0:
                queue = queue_ops.insert(queue, make_items(f'new{step}'))
                check_invariants(queue)
                continue

            queue = edit_randomly(queue, rng, step)

            check_invariants(queue)
            assert queue_ops.normalize(queue) == queue

    @pytest.mark.parametrize('seed', range(20))
    def test_edits_keep_items_and_current(self, seed: int) -> None:
        rng = make_rng(seed)
        queue = queue_ops.set_shuffle(make_tracks(12, current=5), enabled=seed % 2 == 0, rng=rng)

        for _ in range(60):
            current = queue.current_item
            queue = queue_ops.move(queue, rng.randrange(12), rng.randrange(12))

            assert queue.current_item == current
            assert sorted(get_ids(queue)) == sorted(get_ids(make_tracks(12)))


class TestWindow:
    def test_short_queue_is_sent_whole(self) -> None:
        queue = make_tracks(WINDOW_SIZE)

        assert make_window(queue).queue is queue

    @pytest.mark.parametrize('current', [0, 50, 500, 999])
    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_window(self, current: int, is_shuffled: bool) -> None:
        queue = queue_ops.set_shuffle(make_tracks(1000, current), enabled=is_shuffled, rng=make_rng(3))
        window = make_window(queue)

        check_invariants(window.queue)
        assert len(window.queue.items) == WINDOW_SIZE
        assert window.queue.current_item == queue.current_item

    @pytest.mark.parametrize('is_shuffled', [False, True])
    def test_navigation_is_merged(self, is_shuffled: bool) -> None:
        queue = queue_ops.set_shuffle(make_tracks(1000, 500), enabled=is_shuffled, rng=make_rng(3))
        window = make_window(queue)
        index = queue_ops.find_neighbour(window.queue, 1)
        assert index is not None

        merged, _ = merge_window(queue, window, queue_ops.select(window.queue, index))

        assert merged.items == queue.items
        assert merged.shuffle == queue.shuffle
        assert merged.current_index == queue_ops.find_neighbour(queue, 1)

    def test_edit_is_merged(self) -> None:
        queue = make_tracks(1000, 500)
        window = make_window(queue)
        edited = queue_ops.remove(window.queue, (0, WINDOW_SIZE - 1))
        merged, _ = merge_window(queue, window, edited)

        check_invariants(merged)
        assert len(merged.items) == 998
        assert merged.current_item == QueueItem(id='500')

    def test_two_edits_in_a_row(self) -> None:
        queue = make_tracks(1000, 500)
        window = make_window(queue)
        start = window.indices[0]
        first = queue_ops.remove(window.queue, (0,))
        merged, window = merge_window(queue, window, first)
        merged, _ = merge_window(merged, window, queue_ops.remove(first, (0,)))

        assert len(merged.items) == 998
        assert get_ids(merged) == get_ids(queue_ops.remove(queue, (start, start + 1)))

    def test_other_queue_replaces_everything(self) -> None:
        queue = make_tracks(1000, 500)
        other = Queue.from_items(make_items('a', 'b'))
        merged, _ = merge_window(queue, make_window(queue), other)

        assert merged == other
