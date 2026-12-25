"""Модель SetShuffleModeCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import EnumCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message
from yandex_music.ynison.models.v2.shuffle_mode import ShuffleMode


@dataclass
class SetShuffleModeCommand(YnisonV2Message):
    """Установить режим шаффла.

    Attributes:
        shuffle_mode (:obj:`yandex_music.ynison.models.v2.ShuffleMode`): Режим шаффла.
    """

    shuffle_mode: ShuffleMode = field(
        default=ShuffleMode.SHUFFLE_MODE_OFF_BY_DEFAULT, metadata=wire(EnumCodec(ShuffleMode))
    )
