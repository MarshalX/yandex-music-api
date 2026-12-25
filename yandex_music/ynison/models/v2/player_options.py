"""Модель PlayerOptions."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import EnumCodec, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.repeat_mode import RepeatMode
from yandex_music.ynison.models.v2.shuffle import Shuffle


@dataclass
class PlayerOptions(YnisonV2Message):
    """Настройки очереди воспроизведения.

    Attributes:
        repeat_mode (:obj:`yandex_music.ynison.models.v2.RepeatMode`): Режим повтора.
        shuffle (:obj:`yandex_music.ynison.models.v2.Shuffle`, optional):
            Режим шаффла. Если поле отсутствует, шаффл выключен.
    """

    repeat_mode: RepeatMode = field(
        default=RepeatMode.REPEAT_MODE_NONE_BY_DEFAULT, metadata=wire(EnumCodec(RepeatMode))
    )
    shuffle: Optional[Shuffle] = field(default=None, metadata=wire(MessageCodec(Shuffle)))
