from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, ClientType, Track


@model
class ArtistFamiliarCollection(YandexMusicModel):
    """Класс, представляющий материалы артиста из коллекции пользователя.

    Attributes:
        track_count (:obj:`int`, optional): Количество треков.
        album_count (:obj:`int`, optional): Количество альбомов.
        tracks (:obj:`list` из :obj:`yandex_music.Track`, optional): Треки.
        albums (:obj:`list` из :obj:`yandex_music.Album`, optional): Альбомы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_count: Optional[int] = None
    album_count: Optional[int] = None
    tracks: Optional[List['Track']] = None
    albums: Optional[List['Album']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_count, self.album_count, self.tracks, self.albums)
