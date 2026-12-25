"""Модель ActiveDeviceUpdate."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.full_state import FullState
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message


@dataclass
class ActiveDeviceUpdate(YnisonV2Message):
    """Смена активного устройства.

    После этого события новое активное устройство становится источником правды.

    Attributes:
        full_state (:obj:`yandex_music.ynison.models.v2.FullState`, optional):
            Полное состояние, которое было на момент смены активного устройства.
    """

    full_state: Optional[FullState] = field(default=None, metadata=wire(MessageCodec(FullState)))
