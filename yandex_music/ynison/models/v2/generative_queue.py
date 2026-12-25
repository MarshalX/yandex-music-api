"""Модель GenerativeQueue."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.infinite_playable import InfinitePlayable
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message


@dataclass
class GenerativeQueue(YnisonV2Message):
    """Поток нейромузыки.

    Attributes:
        id (:obj:`str`): Идентификатор генеративной очереди.
        playable (:obj:`yandex_music.ynison.models.v2.InfinitePlayable`, optional): Конкретный воспроизводимый поток.
    """

    id: str = field(default='', metadata=wire(STRING))
    playable: Optional[InfinitePlayable] = field(default=None, metadata=wire(MessageCodec(InfinitePlayable)))
