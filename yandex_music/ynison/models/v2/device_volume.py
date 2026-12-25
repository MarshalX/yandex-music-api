"""Модель DeviceVolume."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import DOUBLE, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class DeviceVolume(YnisonV2Message):
    """Громкость устройства.

    Attributes:
        volume (:obj:`float`): Громкость. Значения в интервале [0.0; 1.0].
    """

    volume: float = field(default=0.0, metadata=wire(DOUBLE))
