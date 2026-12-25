"""Модель PhonotekaStartOptions."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import INT64, UINT32, EnumCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message
from yandex_music.ynison.models.v2.repeat_mode import RepeatMode
from yandex_music.ynison.models.v2.shuffle_mode import ShuffleMode


@dataclass
class PhonotekaStartOptions(YnisonV2Message):
    """Настройки запуска фонотеки.

    Attributes:
        initial_index (:obj:`int`, optional): Индекс трека, с которого начать воспроизведение.
        initial_position_ms (:obj:`int`, optional): Начальная позиция воспроизведения в миллисекундах.
        repeat_mode (:obj:`yandex_music.ynison.models.v2.RepeatMode`): Режим повтора.
        shuffle_mode (:obj:`yandex_music.ynison.models.v2.ShuffleMode`): Режим шаффла.
    """

    initial_index: Optional[int] = field(default=None, metadata=wire(UINT32))
    initial_position_ms: Optional[int] = field(default=None, metadata=wire(INT64))
    repeat_mode: RepeatMode = field(
        default=RepeatMode.REPEAT_MODE_NONE_BY_DEFAULT, metadata=wire(EnumCodec(RepeatMode))
    )
    shuffle_mode: ShuffleMode = field(
        default=ShuffleMode.SHUFFLE_MODE_OFF_BY_DEFAULT, metadata=wire(EnumCodec(ShuffleMode))
    )
