"""Модель ApiVersion."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class ApiVersion(YnisonV2Message):
    """Версия контракта клиента.

    Attributes:
        version (:obj:`str`): Номер версии.
    """

    version: str = field(default='', metadata=wire(STRING))
