"""Модель RemovePlayableFromQueueCommand."""

from dataclasses import dataclass, field
from typing import List

from yandex_music.ynison.models.v2._codec import UINT32, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class RemovePlayableFromQueueCommand(YnisonV2Message):
    """Удалить плеяблы из очереди.

    Attributes:
        indices (:obj:`list` из :obj:`int`):
            Индексы в исходном, нешафленном playable_list до применения команды. Индексы должны быть уникальными и
            применяются атомарно: удаление одного элемента не сдвигает индексы остальных элементов в рамках этой
            команды. Каждый индекс должен находиться в диапазоне [0, playable_list.size); иначе вся команда отклоняется.
    """

    indices: List[int] = field(default_factory=list, metadata=wire(RepeatedCodec(UINT32)))
