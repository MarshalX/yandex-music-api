"""Модель PlayArtistRequest."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.artist import Artist
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.phonoteka_start_options import PhonotekaStartOptions


@dataclass
class PlayArtistRequest(YnisonV2Message):
    """Запуск треков исполнителя.

    Attributes:
        artist (:obj:`yandex_music.ynison.models.v2.Artist`, optional): Исполнитель.
        start_options (:obj:`yandex_music.ynison.models.v2.PhonotekaStartOptions`, optional): Настройки запуска.
    """

    artist: Optional[Artist] = field(default=None, metadata=wire(MessageCodec(Artist)))
    start_options: Optional[PhonotekaStartOptions] = field(
        default=None, metadata=wire(MessageCodec(PhonotekaStartOptions))
    )
