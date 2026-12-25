"""Модель Device."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import BOOL, wire
from yandex_music.ynison.models.v2.device_capabilities import DeviceCapabilities
from yandex_music.ynison.models.v2.device_info import DeviceInfo
from yandex_music.ynison.models.v2.device_volume import DeviceVolume
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.session import Session


@dataclass
class Device(YnisonV2Message):
    """Устройство.

    Attributes:
        info (:obj:`yandex_music.ynison.models.v2.DeviceInfo`, optional): Информация об устройстве.
        capabilities (:obj:`yandex_music.ynison.models.v2.DeviceCapabilities`, optional): Настройки доступности.
        session (:obj:`yandex_music.ynison.models.v2.Session`, optional):
            Информация о сессии. Ожидаемо уникальна для каждого отдельно инициализированного подключения.
        is_offline (:obj:`bool`): Оффлайн ли устройство (не подключено к юнисону на данный момент).
        volume_info (:obj:`yandex_music.ynison.models.v2.DeviceVolume`, optional): Состояние громкости устройства.
    """

    info: Optional[DeviceInfo] = field(default=None, metadata=wire(MessageCodec(DeviceInfo)))
    capabilities: Optional[DeviceCapabilities] = field(default=None, metadata=wire(MessageCodec(DeviceCapabilities)))
    session: Optional[Session] = field(default=None, metadata=wire(MessageCodec(Session)))
    is_offline: bool = field(default=False, metadata=wire(BOOL))
    volume_info: Optional[DeviceVolume] = field(default=None, metadata=wire(MessageCodec(DeviceVolume)))
