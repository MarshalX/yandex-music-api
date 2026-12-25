"""Модель PlayPlaylistRequest."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.phonoteka_start_options import PhonotekaStartOptions
from yandex_music.ynison.models.v2.playlist import Playlist


@dataclass
class PlayPlaylistRequest(YnisonV2Message):
    """Запуск плейлиста.

    Attributes:
        playlist (:obj:`yandex_music.ynison.models.v2.Playlist`, optional): Плейлист.
        start_options (:obj:`yandex_music.ynison.models.v2.PhonotekaStartOptions`, optional): Настройки запуска.
    """

    playlist: Optional[Playlist] = field(default=None, metadata=wire(MessageCodec(Playlist)))
    start_options: Optional[PhonotekaStartOptions] = field(
        default=None, metadata=wire(MessageCodec(PhonotekaStartOptions))
    )
