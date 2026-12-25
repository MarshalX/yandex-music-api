"""Модель PlayingStatus."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import BOOL, DOUBLE, INT64, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayingStatus(YnisonV2Message):
    """Статус воспроизведения.

    Attributes:
        progress_ms (:obj:`int`):
            Прогресс проигрываемой сущности. Значение в интервале [0; длина] в миллисекундах. Для infinite-очередей
            равен 0.
        duration_ms (:obj:`int`): Длительность проигрываемой сущности в миллисекундах. Для infinite-очередей равна 0.
        paused (:obj:`bool`): Был ли трек поставлен на паузу.
        playback_speed (:obj:`float`): Скорость воспроизведения.
    """

    progress_ms: int = field(default=0, metadata=wire(INT64))
    duration_ms: int = field(default=0, metadata=wire(INT64))
    paused: bool = field(default=False, metadata=wire(BOOL))
    playback_speed: float = field(default=0.0, metadata=wire(DOUBLE))
