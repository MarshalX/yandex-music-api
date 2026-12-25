"""Общая часть репортёров прослушиваний."""

import abc
import threading
import time
from typing import Callable, Dict, Optional, Sequence, Set, Tuple

from yandex_music import Track
from yandex_music.ynison import messages
from yandex_music.ynison._core.events import SessionEvents
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.outbox import Outbox, logger
from yandex_music.ynison._reports.play_event import PlayEvent
from yandex_music.ynison._reports.play_tracker import PlayTracker
from yandex_music.ynison._reports.report_factory import make_deliveries
from yandex_music.ynison.playback import PlaybackState


def get_now_ms() -> int:
    """Возвращает текущее unix-время в миллисекундах.

    Returns:
        :obj:`int`: Время.
    """
    return int(time.time() * 1000)


class PlayReporterBase(abc.ABC):
    """База репортёров: учёт прослушиваний и очередь отчётов."""

    _INTERVAL = 5.0

    def __init__(self, from_: str, clock: Callable[[], int] = get_now_ms) -> None:
        """Создаёт репортёр.

        Args:
            from_: Место запуска, если в очереди оно не указано.
            clock: Источник текущего unix-времени в миллисекундах.
        """
        self._from = from_
        self._clock = clock
        self._tracker = PlayTracker(messages.generate_request_id)
        self._outbox = Outbox()
        self._lock = threading.Lock()
        self._remembered: Dict[str, bool] = {}
        self._wave_ids: Set[str] = set()
        self._retry_at_sec = 0.0

    @abc.abstractmethod
    def _wake_up(self) -> None:
        """Будит цикл отправки."""

    def _reset(self) -> None:
        with self._lock:
            self._tracker = PlayTracker(messages.generate_request_id, self._clock())
            self._outbox = Outbox()
            self._retry_at_sec = 0.0

    def _poll_state(self, state: PlaybackState, is_active: bool) -> None:
        with self._lock:
            self._store(self._tracker.poll(state, is_active, self._clock()))

    def _observe_event(self, state: PlaybackState, is_active: bool) -> None:
        timestamp_ms = state.status.timestamp_ms
        at_ms = timestamp_ms if timestamp_ms > 0 else self._clock()
        with self._lock:
            self._store(self._tracker.observe(state, is_active, at_ms))

    def _watch(self, events: SessionEvents) -> None:
        events.finished.listeners.append(self._on_finished)
        events.measured.listeners.append(self._on_measured)

    def _on_finished(self, state: PlaybackState) -> None:
        self._record(lambda: self._tracker.finish(state, self._clock()))
        self._wake_up()

    def _on_measured(self, states: Tuple[PlaybackState, PlaybackState]) -> None:
        previous, state = states
        self._record(lambda: self._tracker.measure(previous, state, self._clock()))

    def _record(self, get_events: Callable[[], Sequence[PlayEvent]]) -> None:
        """Учитывает внутреннее событие плеера. Вызывается под его блокировкой, поэтому ошибки только записывает."""
        try:
            with self._lock:
                self._store(get_events())
        except Exception as e:  # noqa: BLE001
            logger.warning('Ynison: прослушивание не учтено из-за ошибки %s', type(e).__name__)

    def _interrupt(self) -> None:
        with self._lock:
            self._store(self._tracker.interrupt(self._clock()))

    def _store(self, events: Sequence[PlayEvent]) -> None:
        for event in events:
            wave = event.play.queue.wave
            is_wave_started = wave is not None and wave.session_id in self._wave_ids
            self._outbox.extend(make_deliveries(event, self._from, is_wave_started))

            if wave is not None and event.play.item.batch_id is not None:
                self._wave_ids.add(wave.session_id)

    def _peek(self) -> Optional[Delivery]:
        with self._lock:
            return self._outbox.peek()

    def _complete(self, delivery: Delivery) -> None:
        with self._lock:
            self._outbox.complete(delivery)

    def _fail(self, delivery: Delivery, error: Exception) -> bool:
        now_sec = time.monotonic()
        with self._lock:
            is_dropped = self._outbox.fail(delivery, error, now_sec)
            if not is_dropped:
                self._retry_at_sec = now_sec + self._INTERVAL

            return is_dropped

    def _get_retry_delay(self) -> float:
        with self._lock:
            return max(0.0, self._retry_at_sec - time.monotonic())

    def _get_wait(self) -> float:
        delay = self._get_retry_delay()

        return min(delay, self._INTERVAL) if delay > 0 else self._INTERVAL

    def _report_undelivered(self) -> None:
        with self._lock:
            count = len(self._outbox)
        if count > 0:
            logger.warning('Ynison: не отправлено отчётов о прослушивании: %d', count)

    def _remember_track(self, track_id: str, tracks: Sequence[Track]) -> bool:
        is_remembered = any(track.remember_position is True for track in tracks)
        self._remembered[track_id] = is_remembered

        return is_remembered
