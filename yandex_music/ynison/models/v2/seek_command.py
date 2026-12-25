"""Модель SeekCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import INT64, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class SeekCommand(YnisonV2Message):
    """Перемотка на указанную позицию.

    Attributes:
        position_ms (:obj:`int`): Позиция в миллисекундах.
    """

    position_ms: int = field(default=0, metadata=wire(INT64))
