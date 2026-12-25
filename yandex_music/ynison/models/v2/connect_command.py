"""Модель ConnectCommand."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.device_snapshot import DeviceSnapshot
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.player_state_snapshot import PlayerStateSnapshot


@dataclass
class ConnectCommand(YnisonV2Message):
    """Команда для подключения к Ynison.

    Отправляется при:

    - Холодном старте.
    - Выключении оффлайн-режима.
    - Появлении сети после отключения.

    Attributes:
        player_state_snapshot (:obj:`yandex_music.ynison.models.v2.PlayerStateSnapshot`, optional):
            Слепок состояния плеера.
        device_snapshot (:obj:`yandex_music.ynison.models.v2.DeviceSnapshot`, optional): Слепок состояния устройства.
    """

    player_state_snapshot: Optional[PlayerStateSnapshot] = field(
        default=None, metadata=wire(MessageCodec(PlayerStateSnapshot))
    )
    device_snapshot: Optional[DeviceSnapshot] = field(default=None, metadata=wire(MessageCodec(DeviceSnapshot)))
