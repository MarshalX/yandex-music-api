"""Управляемые часы для тестов, которые измеряют время воспроизведения."""

import threading

_TICK_MS = 1


class FakeClock:
    """Unix-время, которое идёт по команде теста и на миллисекунду при каждом чтении."""

    def __init__(self) -> None:
        self._now_ms = 1_700_000_000_000
        self._lock = threading.Lock()

    def __call__(self) -> float:
        with self._lock:
            self._now_ms += _TICK_MS

            return self._now_ms / 1000

    def advance(self, seconds: float) -> None:
        with self._lock:
            self._now_ms += round(seconds * 1000)
