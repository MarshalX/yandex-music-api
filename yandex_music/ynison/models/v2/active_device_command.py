"""Модель ActiveDeviceCommand."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class ActiveDeviceCommand(YnisonV2Message):
    """Команда смены активного устройства.

    Attributes:
        device_id (:obj:`str`, optional):
            Если поле заполнено - указанное подключённое устройство становится активным. Если поле отсутствует -
            активное устройство сбрасывается. Присутствующая пустая строка не эквивалентна отсутствию и невалидна.
    """

    device_id: Optional[str] = field(default=None, metadata=wire(STRING))
