"""Модель Track."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class Track(YnisonV2Message):
    """Трек.

    Attributes:
        id (:obj:`str`): Идентификатор трека.
        album_id (:obj:`str`, optional):
            Опциональный идентификатор альбома. Используется вместе с ``id`` для составного идентификатора трека.
    """

    id: str = field(default='', metadata=wire(STRING))
    album_id: Optional[str] = field(default=None, metadata=wire(STRING))
