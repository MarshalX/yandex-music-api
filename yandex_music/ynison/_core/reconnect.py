"""Политика повторных подключений."""

import time
from typing import Callable, List, Optional, Sequence

from yandex_music.exceptions import (
    YnisonDeviceDisplacedError,
    YnisonError,
    YnisonServerError,
    YnisonUnauthorizedError,
)

_REBALANCE_ERROR_CODES = frozenset({'300100001', '300100002'})
_REBALANCE_SERIES_SEC = 60
_STABLE_CONNECTION_SEC = 30


def is_rebalance_error(error: YnisonError) -> bool:
    """Проверяет, что сервер просит сразу подключиться заново с новым редиректом.

    Args:
        error: Ошибка сервера.

    Returns:
        :obj:`bool`: Является ли ошибка перебалансировкой.
    """
    return isinstance(error, YnisonServerError) and error.error_code in _REBALANCE_ERROR_CODES


def is_terminal_error(error: YnisonError) -> bool:
    """Проверяет, что после ошибки переподключаться бессмысленно.

    Терминальные: ошибка аутентификации, вытеснение другим клиентом
    и любые ошибки, для которых сервер просит не возвращаться (`go_away`).

    Args:
        error: Ошибка подключения.

    Returns:
        :obj:`bool`: Является ли ошибка терминальной.
    """
    if isinstance(error, (YnisonUnauthorizedError, YnisonDeviceDisplacedError)):
        return True

    return isinstance(error, YnisonServerError) and bool(error.go_away_seconds)


class ReconnectPolicy:
    """Считает неудачные подключения и задержки между ними.

    Перебалансировка после полученного состояния не считается неудачей, если предыдущая была больше минуты назад.
    Задержка растёт, пока соединение не проработает полминуты: иначе сервер, который отдаёт состояние
    и закрывает соединение, получал бы подключения без пауз.
    """

    def __init__(
        self,
        ladder_ms: Sequence[int],
        max_attempts: Optional[int] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Создаёт политику.

        Args:
            ladder_ms: Задержки по умолчанию в миллисекундах. Последняя повторяется.
            max_attempts: Сколько неудач подряд допускается. :obj:`None` означает без ограничения.
            clock: Часы в секундах.
        """
        self.attempt = 0
        self.ladder_ms: List[int] = list(ladder_ms)
        self.last_error: Optional[YnisonError] = None
        self._default_ladder_ms: List[int] = list(ladder_ms)
        self._max_attempts = max_attempts
        self._go_away_ms: Optional[int] = None
        self._clock = clock
        self._healthy_since: Optional[float] = None
        self._unstable_count = 0
        self._rebalance_count = 0
        self._rebalanced_at: Optional[float] = None

    def remember_error(self, error: YnisonError) -> None:
        """Запоминает ошибку и указания сервера о повторах.

        Args:
            error: Ошибка подключения.
        """
        self.last_error = error

        if not isinstance(error, YnisonServerError):
            return

        if len(error.backoff_ms) > 0:
            self.ladder_ms = error.backoff_ms
        if error.go_away_seconds is not None and error.go_away_seconds > 0:
            self._go_away_ms = error.go_away_seconds * 1000

    def mark_healthy(self) -> None:
        """Сбрасывает счётчик после первого состояния от сервера."""
        self.attempt = 0
        self._go_away_ms = None
        if self._healthy_since is None:
            self._healthy_since = self._clock()

    def next_delay(self, jitter_ms: float) -> float:
        """Увеличивает счётчик и возвращает задержку перед следующей попыткой.

        Args:
            jitter_ms: Случайная добавка в миллисекундах.

        Returns:
            :obj:`float`: Задержка в секундах.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Последняя ошибка, если попытки закончились.
        """
        healthy_since, self._healthy_since = self._healthy_since, None
        self._count_failure(has_state=healthy_since is not None)
        if healthy_since is not None:
            self._count_unstable(healthy_since)

        if self._max_attempts is not None and self.attempt > self._max_attempts:
            raise (
                self.last_error if self.last_error is not None else YnisonError('Не удалось переподключиться к Ynison')
            )

        if self._go_away_ms is not None:
            go_away_ms = self._go_away_ms
            self._go_away_ms = None

            return go_away_ms / 1000

        ladder_ms = self.ladder_ms if len(self.ladder_ms) > 0 else self._default_ladder_ms
        step = max(self.attempt, self._unstable_count, 1)
        base_ms = ladder_ms[min(step, len(ladder_ms)) - 1]

        return (base_ms + jitter_ms) / 1000

    def _count_failure(self, has_state: bool) -> None:
        if not has_state or self.last_error is None or not is_rebalance_error(self.last_error):
            self.attempt += 1

            return

        self._count_rebalance()
        self.attempt = max(self.attempt, self._rebalance_count - 1)

    def _count_unstable(self, healthy_since: float) -> None:
        is_stable = self._clock() - healthy_since >= _STABLE_CONNECTION_SEC
        self._unstable_count = 0 if is_stable else self._unstable_count + 1

    def _count_rebalance(self) -> None:
        now = self._clock()
        is_series = self._rebalanced_at is not None and now - self._rebalanced_at < _REBALANCE_SERIES_SEC

        self._rebalance_count = self._rebalance_count + 1 if is_series else 1
        self._rebalanced_at = now
