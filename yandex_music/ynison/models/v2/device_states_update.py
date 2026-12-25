"""Модель DeviceStatesUpdate."""

from dataclasses import dataclass, field
from typing import List

from yandex_music.ynison.models.v2._codec import RepeatedCodec, wire
from yandex_music.ynison.models.v2.device import Device
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message


@dataclass
class DeviceStatesUpdate(YnisonV2Message):
    """Обновление состояния устройств.

    Получатели обязаны применить полученное значение громкости локально и не должны отправлять ``VolumeCommand``
    вследствие его применения.

    Attributes:
        devices (:obj:`list` из :obj:`yandex_music.ynison.models.v2.Device`): Список устройств.
    """

    devices: List[Device] = field(default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(Device))))
