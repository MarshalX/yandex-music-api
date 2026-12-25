"""Модель MovePlayableInQueueCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import UINT32, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class MovePlayableInQueueCommand(YnisonV2Message):
    """Переместить плеяблы в очереди.

    Attributes:
        source_index (:obj:`int`):
            Индекс перемещаемого элемента в исходном, нешафленном playable_list до применения команды. Должен находиться
            в диапазоне [0, playable_list.size).
        destination_index (:obj:`int`):
            Итоговый индекс элемента в исходном, нешафленном playable_list после применения команды. Должен находиться в
            диапазоне [0, playable_list.size).
    """

    source_index: int = field(default=0, metadata=wire(UINT32))
    destination_index: int = field(default=0, metadata=wire(UINT32))
