"""Модель PhonotekaSource."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import EnumCodec, first_set, wire
from yandex_music.ynison.models.v2.album import Album
from yandex_music.ynison.models.v2.artist import Artist
from yandex_music.ynison.models.v2.entity_context import EntityContext
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.playlist import Playlist
from yandex_music.ynison.models.v2.source_track import SourceTrack


@dataclass
class PhonotekaSource(YnisonV2Message):
    """Фонотечный источник попадания трека в очередь.

    Attributes:
        artist (:obj:`yandex_music.ynison.models.v2.Artist`, optional): Исполнитель. Входит в oneof ``entity``.
        playlist (:obj:`yandex_music.ynison.models.v2.Playlist`, optional): Плейлист. Входит в oneof ``entity``.
        album (:obj:`yandex_music.ynison.models.v2.Album`, optional): Альбом. Входит в oneof ``entity``.
        source_track (:obj:`yandex_music.ynison.models.v2.SourceTrack`, optional):
            Трек-источник для похожего трека. Задаётся вместе с ``EntityContext.SIMILAR_TRACKS``. Входит в oneof
            ``entity``.
        entity_context (:obj:`yandex_music.ynison.models.v2.EntityContext`): Контекст воспроизведения.
    """

    artist: Optional[Artist] = field(default=None, metadata=wire(MessageCodec(Artist), oneof='entity'))
    playlist: Optional[Playlist] = field(default=None, metadata=wire(MessageCodec(Playlist), oneof='entity'))
    album: Optional[Album] = field(default=None, metadata=wire(MessageCodec(Album), oneof='entity'))
    source_track: Optional[SourceTrack] = field(default=None, metadata=wire(MessageCodec(SourceTrack), oneof='entity'))
    entity_context: EntityContext = field(
        default=EntityContext.BASED_ON_ENTITY_BY_DEFAULT, metadata=wire(EnumCodec(EntityContext))
    )

    @property
    def entity(self) -> Optional[Union[Artist, Playlist, Album, SourceTrack]]:
        """Заполненное поле из oneof ``entity``.

        Сущность - источник, к которому трек принадлежал до попадания в очередь ``WaveQueue``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(self.artist, self.playlist, self.album, self.source_track)
