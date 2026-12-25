"""Модель FullState."""

from dataclasses import dataclass, field
from typing import List, Optional

from yandex_music.ynison.models.v2._codec import STRING, RepeatedCodec, wire
from yandex_music.ynison.models.v2.device import Device
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_state_snapshot import PlayerStateSnapshot


@dataclass
class FullState(YnisonV2Message):
    """Полное состояние.

    Attributes:
        player_state (:obj:`yandex_music.ynison.models.v2.PlayerStateSnapshot`, optional): Полное состояние плеера.
        devices (:obj:`list` из :obj:`yandex_music.ynison.models.v2.Device`): Список подключенных устройств.
        active_device_id (:obj:`str`, optional):
            Идентификатор активного устройства. Если поле отсутствует - в группе нет активного устройства.
    """

    player_state: Optional[PlayerStateSnapshot] = field(default=None, metadata=wire(MessageCodec(PlayerStateSnapshot)))
    devices: List[Device] = field(default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(Device))))
    active_device_id: Optional[str] = field(default=None, metadata=wire(STRING))
