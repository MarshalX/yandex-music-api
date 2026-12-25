"""Модель SetRepeatModeCommand."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import EnumCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message
from yandex_music.ynison.models.v2.repeat_mode import RepeatMode


@dataclass
class SetRepeatModeCommand(YnisonV2Message):
    """Установить режим повтора.

    Attributes:
        repeat_mode (:obj:`yandex_music.ynison.models.v2.RepeatMode`): Режим повтора.
    """

    repeat_mode: RepeatMode = field(
        default=RepeatMode.REPEAT_MODE_NONE_BY_DEFAULT, metadata=wire(EnumCodec(RepeatMode))
    )
