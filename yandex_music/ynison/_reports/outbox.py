"""Очередь неотправленных отчётов."""

import logging
from collections import deque
from typing import Deque, Optional, Sequence

from yandex_music.exceptions import BadRequestError, NetworkError, NotFoundError, YandexMusicError
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.progress_delivery import ProgressDelivery

logger = logging.getLogger('yandex_music.ynison')

_MAX_SIZE = 100
RETRY_PERIOD_SEC = 300.0
""":obj:`float`: Сколько секунд после первой ошибки отправка отчёта повторяется."""


class Outbox:
    """Хранит отчёты до отправки. Самые старые вытесняются, если их накопилось слишком много."""

    def __init__(self) -> None:
        self._deliveries: Deque[Delivery] = deque()
        self._first_failure_sec: Optional[float] = None

    def __len__(self) -> int:
        return len(self._deliveries)

    def extend(self, deliveries: Sequence[Delivery]) -> None:
        """Добавляет отчёты. Новая позиция заменяет неотправленную позицию того же трека.

        Args:
            deliveries: Отчёты по порядку.
        """
        for delivery in deliveries:
            if isinstance(delivery, ProgressDelivery):
                self._drop_progress(delivery.track_id)

            self._deliveries.append(delivery)

        displaced = len(self._deliveries) - _MAX_SIZE
        if displaced > 0:
            for _ in range(displaced):
                self.complete(self._deliveries[0])
            logger.warning('Ynison: вытеснено неотправленных отчётов о прослушивании: %d', displaced)

    def peek(self) -> Optional[Delivery]:
        """Возвращает следующий отчёт, не удаляя его.

        Returns:
            :obj:`Delivery` | :obj:`None`: Отчёт или :obj:`None`, если отправлять нечего.
        """
        return self._deliveries[0] if len(self._deliveries) > 0 else None

    def complete(self, delivery: Delivery) -> None:
        """Удаляет отправленный отчёт.

        Args:
            delivery: Отчёт.
        """
        if self.peek() is delivery:
            self._first_failure_sec = None
        if delivery in self._deliveries:
            self._deliveries.remove(delivery)

    def fail(self, delivery: Delivery, error: Exception, now_sec: float) -> bool:
        """Решает, что делать с отчётом после ошибки.

        Args:
            delivery: Отчёт.
            error: Ошибка.
            now_sec: Текущее время монотонных часов в секундах.

        Returns:
            :obj:`bool`: :obj:`True`, если отчёт отброшен и можно отправлять следующий. :obj:`False`,
                если его нужно повторить позже.
        """
        if self._first_failure_sec is None or self.peek() is not delivery:
            self._first_failure_sec = now_sec

        is_retryable = isinstance(error, NetworkError) and not isinstance(error, (BadRequestError, NotFoundError))

        if is_retryable and now_sec - self._first_failure_sec < RETRY_PERIOD_SEC:
            logger.debug('Ynison: отчёт будет отправлен повторно: %r', error)

            return False

        if isinstance(error, YandexMusicError):
            logger.warning('Ynison: отчёт о прослушивании не отправлен: %r', error)
        else:
            logger.warning('Ynison: отчёт о прослушивании отброшен из-за ошибки %s', type(error).__name__)
        self.complete(delivery)

        return True

    def _drop_progress(self, track_id: str) -> None:
        outdated = [
            item for item in self._deliveries if isinstance(item, ProgressDelivery) and item.track_id == track_id
        ]
        for delivery in outdated:
            self.complete(delivery)
