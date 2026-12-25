"""Модель DeviceInfo."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, EnumCodec, wire
from yandex_music.ynison.models.v2.device_type import DeviceType
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class DeviceInfo(YnisonV2Message):
    """Информация об устройстве.

    Attributes:
        device_id (:obj:`str`): device id устройства.
        title (:obj:`str`): Название устройства.
        type (:obj:`yandex_music.ynison.models.v2.DeviceType`): Тип устройства.
        app_name (:obj:`str`): Информация о клиентском приложении подключенного устройства.
        app_version (:obj:`str`): Информация о версии клиентского приложения подключенного устройства.
    """

    device_id: str = field(default='', metadata=wire(STRING))
    title: str = field(default='', metadata=wire(STRING))
    type: DeviceType = field(default=DeviceType.UNSPECIFIED, metadata=wire(EnumCodec(DeviceType)))
    app_name: str = field(default='', metadata=wire(STRING))
    app_version: str = field(default='', metadata=wire(STRING))
