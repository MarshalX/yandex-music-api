"""Получение новых треков волны."""

import logging
from dataclasses import replace
from typing import List, Optional

from yandex_music import RotorSessionTracks
from yandex_music.exceptions import YnisonError
from yandex_music.ynison._core.queue import choose_recommendations
from yandex_music.ynison._sources.wave import get_history, make_wave_items
from yandex_music.ynison.playback import Queue, QueueItem, Source, SourceType

_MAX_REQUESTS = 3

logger = logging.getLogger('yandex_music.ynison')


class WaveExtension:
    """Запросы продолжения волны, пока сервер не вернёт новый трек.

    Если новых треков нет после нескольких запросов, подходят уже сыгранные.
    """

    def __init__(self, queue: Queue) -> None:
        """Начинает продолжение.

        Args:
            queue: Очередь с сессией волны.
        """
        self._queue = queue
        self._items: List[QueueItem] = []
        self._request_count = 0
        self._is_finished = queue.wave is None or len(queue.wave.recommended) > 0

    @property
    def is_finished(self) -> bool:
        """Больше запросов не нужно."""
        return self._is_finished

    @property
    def session_id(self) -> str:
        """Сессия волны для запроса."""
        return self._queue.wave.session_id if self._queue.wave is not None else ''

    @property
    def history(self) -> List[str]:
        """Треки, которые сервер не должен рекомендовать повторно, вместе с уже отклонёнными."""
        rejected = {item.id for item in self._items}
        played = [item for item in self._queue.items if item.id not in rejected]

        return get_history([*played, *self._items])

    @property
    def items(self) -> List[QueueItem]:
        """Подходящие рекомендации: новые, а если их нет, уже сыгранные треки.

        Последний трек очереди возвращается, только если других нет. Плеер повторит его, когда очередь доиграет.
        """
        return choose_recommendations(self._queue, self._items, is_finished=True)

    def receive(self, response: Optional[RotorSessionTracks]) -> None:
        """Принимает ответ API.

        Args:
            response: Ответ.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если сервер не знает сессию волны.
        """
        if response is None:
            self._is_finished = True

            return
        if response.unknown_session is True:
            raise YnisonError(f'Сервер не знает сессию волны {self.session_id}')

        received = make_wave_items(response.sequence, response.batch_id, self._get_source(), self._items)
        self._items.extend(received)
        self._request_count += 1

        queued = {item.id for item in self._queue.items}
        has_new = any(item.id not in queued for item in received)
        self._is_finished = has_new or len(received) == 0 or self._request_count == _MAX_REQUESTS

        if response.terminated is True:
            self._finish_wave(has_new)

    def _finish_wave(self, has_new: bool) -> None:
        logger.info('Ynison: сервер завершил волну')
        self._is_finished = True

        if not has_new:
            self._items.clear()

    def _get_source(self) -> Source:
        source = self._queue.source
        if source is None or source.type is not SourceType.WAVE:
            source = Source.wave(self._queue.wave.seeds if self._queue.wave is not None else ())

        return replace(source, analytics=self._queue.analytics)
