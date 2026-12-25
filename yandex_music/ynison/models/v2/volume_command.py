"""Модель VolumeCommand."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.device_volume import DeviceVolume
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message


@dataclass
class VolumeCommand(YnisonV2Message):
    """Команда обновления громкости устройства.

    Вызванное командой обновление не отправляется инициировавшему подключению. Остальным подключениям сервер отправляет
    ``DeviceStatesUpdate`` с новым состоянием целевого устройства.

    Attributes:
        device_id (:obj:`str`): Идентификатор устройства, громкость которого меняется.
        volume_info (:obj:`yandex_music.ynison.models.v2.DeviceVolume`, optional): Громкость устройства.
    """

    device_id: str = field(default='', metadata=wire(STRING))
    volume_info: Optional[DeviceVolume] = field(default=None, metadata=wire(MessageCodec(DeviceVolume)))
