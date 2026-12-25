"""Модель SetPlaybackSpeedCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import DOUBLE, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class SetPlaybackSpeedCommand(YnisonV2Message):
    """Установить скорость воспроизведения.

    Attributes:
        speed (:obj:`float`): Скорость воспроизведения.
    """

    speed: float = field(default=0.0, metadata=wire(DOUBLE))
