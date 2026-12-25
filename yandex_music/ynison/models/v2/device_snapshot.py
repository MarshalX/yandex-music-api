"""Модель DeviceSnapshot."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import BOOL, EnumCodec, wire
from yandex_music.ynison.models.v2.connection_type import ConnectionType
from yandex_music.ynison.models.v2.device_capabilities import DeviceCapabilities
from yandex_music.ynison.models.v2.device_info import DeviceInfo
from yandex_music.ynison.models.v2.device_volume import DeviceVolume
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message


@dataclass
class DeviceSnapshot(YnisonV2Message):
    """Информация об устройстве, передаваемая на сервер для инициализации.

    Attributes:
        info (:obj:`yandex_music.ynison.models.v2.DeviceInfo`, optional): Информация об устройстве.
        capabilities (:obj:`yandex_music.ynison.models.v2.DeviceCapabilities`, optional): Настройки доступности.
        volume_info (:obj:`yandex_music.ynison.models.v2.DeviceVolume`, optional): Состояние громкости устройства.
        connection_type (:obj:`yandex_music.ynison.models.v2.ConnectionType`):
            Начальный тип подключения при создании сессии. В рамках уже созданной сессии тип может быть изменён через
            ``SessionParamsCommand``.
        is_currently_active (:obj:`bool`):
            Считает ли устройство себя активным (играет звук или готово начать играть звук сразу после снятия с паузы).
            При значении true устройство станет активным, если его состояние актуально.
    """

    info: Optional[DeviceInfo] = field(default=None, metadata=wire(MessageCodec(DeviceInfo)))
    capabilities: Optional[DeviceCapabilities] = field(default=None, metadata=wire(MessageCodec(DeviceCapabilities)))
    volume_info: Optional[DeviceVolume] = field(default=None, metadata=wire(MessageCodec(DeviceVolume)))
    connection_type: ConnectionType = field(
        default=ConnectionType.UNSPECIFIED_TYPE, metadata=wire(EnumCodec(ConnectionType))
    )
    is_currently_active: bool = field(default=False, metadata=wire(BOOL))
