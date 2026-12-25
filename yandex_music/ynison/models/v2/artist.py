"""Модель Artist."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class Artist(YnisonV2Message):
    """Исполнитель.

    Attributes:
        id (:obj:`str`): Идентификатор исполнителя.
    """

    id: str = field(default='', metadata=wire(STRING))
