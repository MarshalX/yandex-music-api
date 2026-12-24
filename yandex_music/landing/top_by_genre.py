from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, ClientType, MetatagArtistEntry, Pager, Track


@model
class TopByGenre(YandexMusicModel):
    """Класс, представляющий популярное в жанре.

    Note:
        Заполняется только список запрошенной категории.

    Attributes:
        genre (:obj:`str`, optional): Уникальный идентификатор жанра.
        pager (:obj:`yandex_music.Pager`, optional): Пагинатор.
        albums (:obj:`list` из :obj:`yandex_music.Album`, optional): Альбомы.
        artists (:obj:`list` из :obj:`yandex_music.MetatagArtistEntry`, optional): Исполнители с популярными треками.
        tracks (:obj:`list` из :obj:`yandex_music.Track`, optional): Треки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    genre: Optional[str] = None
    pager: Optional['Pager'] = None
    albums: Optional[List['Album']] = None
    artists: Optional[List['MetatagArtistEntry']] = None
    tracks: Optional[List['Track']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.genre, self.albums, self.artists, self.tracks)
