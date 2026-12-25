"""Модель DeviceCapabilities."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import BOOL, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class DeviceCapabilities(YnisonV2Message):
    """Настройки доступности устройства.

    Attributes:
        can_be_player (:obj:`bool`): Может ли устройство быть активным и проигрывать сущности.
        can_be_remote_controller (:obj:`bool`): Может ли устройство быть пультом.
        can_be_volume_controlled (:obj:`bool`):
            Разрешает другим устройствам изменять громкость этого устройства через Ynison.
    """

    can_be_player: bool = field(default=False, metadata=wire(BOOL))
    can_be_remote_controller: bool = field(default=False, metadata=wire(BOOL))
    can_be_volume_controlled: bool = field(default=False, metadata=wire(BOOL))
