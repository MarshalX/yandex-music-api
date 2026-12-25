"""Модель PlayAlbumRequest."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.album import Album
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.phonoteka_start_options import PhonotekaStartOptions


@dataclass
class PlayAlbumRequest(YnisonV2Message):
    """Запуск альбома.

    Attributes:
        album (:obj:`yandex_music.ynison.models.v2.Album`, optional): Альбом.
        start_options (:obj:`yandex_music.ynison.models.v2.PhonotekaStartOptions`, optional): Настройки запуска.
    """

    album: Optional[Album] = field(default=None, metadata=wire(MessageCodec(Album)))
    start_options: Optional[PhonotekaStartOptions] = field(
        default=None, metadata=wire(MessageCodec(PhonotekaStartOptions))
    )
