from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, AlbumTrailerStatus, Artist, ClientType


@model
class SearchBestAlbum(YandexMusicModel):
    """Класс, представляющий альбом среди лучших результатов поиска.

    Note:
        Используется для альбомов, новых релизов, подкастов и книг.

    Attributes:
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        trailer (:obj:`yandex_music.AlbumTrailerStatus`, optional): Статус доступности трейлера.
        likes_count (:obj:`int`, optional): Количество отметок "Мне нравится".
        release_date (:obj:`str`, optional): Дата релиза в формате ISO 8601.
        release_year (:obj:`str` | :obj:`int`, optional): Год релиза.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album: Optional['Album'] = None
    artists: Optional[List['Artist']] = None
    trailer: Optional['AlbumTrailerStatus'] = None
    likes_count: Optional[int] = None
    release_date: Optional[str] = None
    release_year: Optional[Union[str, int]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.album,
            self.artists,
            self.trailer,
            self.likes_count,
            self.release_date,
            self.release_year,
        )
