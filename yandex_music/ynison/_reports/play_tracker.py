"""Учёт прослушиваний по состояниям плеера."""

from dataclasses import replace
from typing import Callable, List, Optional

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._reports.play_event import PlayEvent, PlayEventKind
from yandex_music.ynison._reports.tracked_play import ChangeReason, TrackedPlay
from yandex_music.ynison.playback import ItemType, PlaybackState, PlaybackStatus, Queue, RepeatMode

PROGRESS_INTERVAL_MS = 30_000
_END_TOLERANCE_MS = 2000
_START_TOLERANCE_MS = 1000
_SEEK_TOLERANCE_MS = 2000
_ROUNDING_MS = 500


class PlayTracker:
    """Превращает состояния плеера в события прослушиваний.

    Прослушанное время это время звучания на любой скорости. Пауза, перемотка и буферизация в него не входят.
    """

    def __init__(self, new_id: Callable[[], str], started_ms: int = 0) -> None:
        """Создаёт учёт.

        Args:
            new_id: Генератор идентификаторов прослушиваний.
            started_ms: Unix-время начала учёта в миллисекундах. Более раннее воспроизведение не учитывается.
        """
        self._new_id = new_id
        self._play: Optional[TrackedPlay] = None
        self._state = PlaybackState()
        self._observed_ms = started_ms
        self._saved_ms = 0
        self._finished_position_ms: Optional[int] = None

    def observe(self, state: PlaybackState, is_active: bool, at_ms: int) -> List[PlayEvent]:
        """Принимает изменение состояния плеера.

        Изменения старше уже принятого пропускаются.

        Args:
            state: Состояние.
            is_active: Играет ли звук это устройство.
            at_ms: Unix-время изменения в миллисекундах.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._reports.play_event.PlayEvent`: События по порядку.
        """
        if at_ms < self._observed_ms:
            return []
        if not is_active:
            return self.interrupt(at_ms)

        return self._change(state, at_ms)

    def _change(self, state: PlaybackState, at_ms: int, is_measured: bool = False) -> List[PlayEvent]:
        events: List[PlayEvent] = []

        if self._play is not None:
            reason = self._get_change_reason(self._play, state, at_ms)
            if reason is None:
                self._play = self._continue(self._play, state.status, at_ms, is_measured)
                events.extend(self._get_pause_progress(self._play, state.status, at_ms))
            else:
                is_natural = reason is ChangeReason.FINISH and self._is_same_item(state.queue)
                events.append(self._end(self._play, reason, at_ms, is_natural))

        can_start = self._play is None and self._can_start(state, at_ms)
        self._state = state
        self._observed_ms = at_ms

        if can_start:
            events.append(self._start(state, at_ms))

        return events

    def poll(self, state: PlaybackState, is_active: bool, now_ms: int) -> List[PlayEvent]:
        """Принимает текущее состояние плеера и раз в полминуты сообщает позицию.

        Изменение, о котором ещё не сообщили через :meth:`observe`, учитывается на момент, когда оно произошло.

        Args:
            state: Текущее состояние.
            is_active: Играет ли звук это устройство.
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._reports.play_event.PlayEvent`: События по порядку.
        """
        if not is_active:
            return self.interrupt(now_ms)

        changed_ms = state.status.timestamp_ms
        if self._play is None:
            changed_ms = max(changed_ms, self._observed_ms)

        events = self.observe(state, is_active, min(changed_ms, now_ms))
        if self._play is None or self._state.status.paused or now_ms - self._saved_ms < PROGRESS_INTERVAL_MS:
            return events

        play = replace(self._play, position_ms=self._state.status.get_position_ms(now_ms))

        return [*events, self._save_progress(play, now_ms)]

    def measure(self, previous: PlaybackState, state: PlaybackState, now_ms: int) -> List[PlayEvent]:
        """Принимает позицию, которую уточнил плеер. Отставание от ожидаемой считается буферизацией.

        Args:
            previous: Состояние до уточнения.
            state: Состояние после уточнения.
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._reports.play_event.PlayEvent`: События по порядку.
        """
        events = self.poll(previous, is_active=True, now_ms=now_ms)
        at_ms = max(state.status.timestamp_ms, self._observed_ms)

        return [*events, *self._change(state, at_ms, is_measured=True)]

    def finish(self, state: PlaybackState, now_ms: int) -> List[PlayEvent]:
        """Заканчивает прослушивание, потому что трек доиграл до конца.

        Args:
            state: Состояние перед выбором следующего трека.
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._reports.play_event.PlayEvent`: События по порядку.
        """
        events = self.poll(state, is_active=True, now_ms=now_ms)
        self._observed_ms = max(self._observed_ms, now_ms)

        if self._play is not None:
            self._finished_position_ms = self._state.status.get_position_ms(now_ms)
            events.append(self._end(self._play, ChangeReason.FINISH, now_ms, is_natural=True))

        return events

    def interrupt(self, now_ms: int) -> List[PlayEvent]:
        """Заканчивает прослушивание, потому что устройство больше не играет.

        Args:
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._reports.play_event.PlayEvent`: События по порядку.
        """
        self._observed_ms = max(self._observed_ms, now_ms)
        if self._play is None:
            return []

        is_finished = self._is_near_end(self._play, now_ms)
        reason = ChangeReason.FINISH if is_finished else ChangeReason.IN_PROGRESS

        return [self._end(self._play, reason, now_ms)]

    def _start(self, state: PlaybackState, at_ms: int) -> PlayEvent:
        item = state.queue.items[state.queue.current_index]
        position_ms = state.status.get_position_ms(at_ms)
        duration_ms = state.status.duration_ms if state.status.duration_ms > 0 else item.duration_ms

        self._finished_position_ms = None
        self._saved_ms = at_ms
        self._play = TrackedPlay(
            id=self._new_id(),
            item=item,
            queue=state.queue,
            started_ms=at_ms,
            start_position_ms=position_ms,
            position_ms=position_ms,
            duration_ms=duration_ms,
        )

        return PlayEvent(PlayEventKind.STARTED, self._play, at_ms)

    def _continue(self, play: TrackedPlay, status: PlaybackStatus, at_ms: int, is_measured: bool) -> TrackedPlay:
        previous = self._state.status
        position_ms = status.get_position_ms(at_ms)
        expected_ms = previous.get_position_ms(at_ms)

        can_lag = is_measured or previous.paused != status.paused
        is_buffered = can_lag and play.position_ms <= position_ms < expected_ms
        reached_ms = position_ms if is_buffered else expected_ms
        is_seeked = not is_buffered and abs(position_ms - expected_ms) > _SEEK_TOLERANCE_MS

        return replace(
            play,
            position_ms=position_ms,
            duration_ms=status.duration_ms if status.duration_ms > 0 else play.duration_ms,
            played_ms=play.played_ms + self._get_sounded_ms(play, reached_ms),
            was_paused=play.was_paused or status.paused,
            was_seeked=play.was_seeked or is_seeked,
        )

    def _get_sounded_ms(self, play: TrackedPlay, position_ms: int) -> int:
        speed = self._state.status.speed

        return round(max(0, position_ms - play.position_ms) / (speed if speed > 0 else 1))

    def _end(self, play: TrackedPlay, reason: ChangeReason, at_ms: int, is_natural: bool = False) -> PlayEvent:
        position_ms = self._state.status.get_position_ms(at_ms)
        played_ms = play.played_ms + self._get_sounded_ms(play, position_ms)

        if reason is ChangeReason.FINISH and play.duration_ms > 0:
            position_ms = play.duration_ms
        if abs(play.duration_ms - played_ms) < _ROUNDING_MS:
            played_ms = play.duration_ms

        self._play = None
        ended = replace(
            play,
            position_ms=position_ms,
            played_ms=played_ms,
            is_repeated=is_natural and self._state.queue.repeat_mode is RepeatMode.ONE,
        )

        return PlayEvent(PlayEventKind.ENDED, ended, at_ms, reason)

    def _get_pause_progress(self, play: TrackedPlay, status: PlaybackStatus, at_ms: int) -> List[PlayEvent]:
        if not status.paused or self._state.status.paused:
            return []

        return [self._save_progress(play, at_ms)]

    def _save_progress(self, play: TrackedPlay, at_ms: int) -> PlayEvent:
        self._saved_ms = at_ms

        return PlayEvent(PlayEventKind.PROGRESS, play, at_ms)

    def _get_change_reason(self, play: TrackedPlay, state: PlaybackState, at_ms: int) -> Optional[ChangeReason]:
        is_near_end = self._is_near_end(play, at_ms)
        position_ms = state.status.get_position_ms(at_ms)
        expected_ms = self._state.status.get_position_ms(at_ms)
        is_restarted = position_ms <= _START_TOLERANCE_MS and position_ms < expected_ms - _SEEK_TOLERANCE_MS

        if not self._is_same_item(state.queue):
            return ChangeReason.FINISH if is_near_end else _get_direction(self._state.queue, state.queue)
        if is_restarted and state.queue.generation != self._state.queue.generation:
            return ChangeReason.FINISH if is_near_end else ChangeReason.OTHER_TRACK
        if is_restarted and is_near_end and state.queue.repeat_mode is not RepeatMode.NONE:
            return ChangeReason.FINISH
        if state.status.paused and 0 < play.duration_ms <= position_ms:
            return ChangeReason.FINISH if is_near_end else ChangeReason.SKIP

        return None

    def _is_still_finished(self, position_ms: int) -> bool:
        if self._finished_position_ms is None or position_ms <= _START_TOLERANCE_MS:
            return False

        return position_ms >= self._finished_position_ms - _SEEK_TOLERANCE_MS

    def _is_near_end(self, play: TrackedPlay, at_ms: int) -> bool:
        position_ms = self._state.status.get_position_ms(at_ms)

        return play.duration_ms > 0 and position_ms >= play.duration_ms - _END_TOLERANCE_MS

    def _is_same_item(self, queue: Queue) -> bool:
        previous = self._state.queue
        if previous.current_item is None or queue.current_item is None:
            return False
        if previous.current_item.id != queue.current_item.id:
            return False

        is_same_list = [item.id for item in previous.items] == [item.id for item in queue.items]

        return not is_same_list or previous.current_index == queue.current_index

    def _can_start(self, state: PlaybackState, at_ms: int) -> bool:
        item = state.current_item
        if item is None or item.type is not ItemType.TRACK or state.status.paused:
            return False

        position_ms = state.status.get_position_ms(at_ms)
        if self._is_same_item(state.queue) and self._is_still_finished(position_ms):
            return False

        return state.status.duration_ms <= 0 or position_ms < state.status.duration_ms


def _get_direction(previous: Queue, queue: Queue) -> ChangeReason:
    if previous.generation != queue.generation or queue.current_item is None:
        return ChangeReason.OTHER_TRACK

    wrap = previous.repeat_mode is RepeatMode.ALL
    next_index = queue_ops.find_neighbour(previous, 1, wrap)

    if queue.current_index == (next_index if next_index is not None else len(previous.items)):
        return ChangeReason.SKIP
    if queue.current_index == queue_ops.find_neighbour(previous, -1, wrap):
        return ChangeReason.BACK_SKIP

    return ChangeReason.OTHER_TRACK
