import time
from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.playback.state_version import StateVersion


@dataclass(frozen=True)
class PlaybackStatus:
    """Класс, представляющий статус воспроизведения.

    Позиция верна на момент :attr:`timestamp_ms`. Текущую возвращает :meth:`get_position_ms`.

    Attributes:
        position_ms (:obj:`int`): Позиция в миллисекундах.
        duration_ms (:obj:`int`): Длительность в миллисекундах. `0`, если неизвестна.
        paused (:obj:`bool`): Стоит ли воспроизведение на паузе.
        speed (:obj:`float`): Скорость воспроизведения.
        timestamp_ms (:obj:`int`): Unix-время в миллисекундах, на которое верна позиция.
        version (:obj:`yandex_music.ynison.playback.StateVersion`): Версия последнего изменения.
        raw (:obj:`object`, optional): Исходное сообщение протокола. Нужно, чтобы вернуть серверу неизвестные поля.
    """

    position_ms: int = 0
    duration_ms: int = 0
    paused: bool = True
    speed: float = 1.0
    timestamp_ms: int = 0
    version: StateVersion = field(default_factory=StateVersion, compare=False)
    raw: Optional[object] = field(default=None, repr=False, compare=False)

    def get_position_ms(self, now_ms: Optional[int] = None) -> int:
        """Возвращает позицию с учётом прошедшего времени.

        Args:
            now_ms: Текущее unix-время в миллисекундах. По умолчанию системное.

        Returns:
            :obj:`int`: Позиция в миллисекундах, не больше длительности трека.
        """
        position_ms = self.position_ms

        if not self.paused and self.timestamp_ms > 0:
            now_ms = now_ms if now_ms is not None else int(time.time() * 1000)
            position_ms += int(max(0, now_ms - self.timestamp_ms) * self.speed)

        return min(position_ms, self.duration_ms) if self.duration_ms > 0 else position_ms
