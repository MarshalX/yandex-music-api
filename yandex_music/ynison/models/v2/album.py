"""Модель Album."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, EnumCodec, wire
from yandex_music.ynison.models.v2.album_type import AlbumType
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class Album(YnisonV2Message):
    """Альбом.

    Attributes:
        id (:obj:`str`): Идентификатор альбома.
        type (:obj:`yandex_music.ynison.models.v2.AlbumType`): Тип альбома.
    """

    id: str = field(default='', metadata=wire(STRING))
    type: AlbumType = field(default=AlbumType.ALBUM_TYPE_UNKNOWN, metadata=wire(EnumCodec(AlbumType)))
