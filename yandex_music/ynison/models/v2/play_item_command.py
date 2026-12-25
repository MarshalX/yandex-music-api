"""Модель PlayItemCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import UINT32, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayItemCommand(YnisonV2Message):
    """Воспроизвести трек по индексу в очереди.

    Attributes:
        index (:obj:`int`):
            Индекс элемента в исходном, нешафленном playable_list. Должен находиться в диапазоне [0,
            playable_list.size).
    """

    index: int = field(default=0, metadata=wire(UINT32))
