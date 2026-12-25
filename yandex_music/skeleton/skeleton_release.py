from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, AlbumTrailerStatus, Artist, ClientType, Cover


@model
class SkeletonRelease(YandexMusicModel):
    """Класс, представляющий релиз в блоке скелетона.

    Attributes:
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        release_date (:obj:`str`, optional): Дата релиза.
        trailer (:obj:`yandex_music.AlbumTrailerStatus`, optional): Доступность трейлера.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album: Optional['Album'] = None
    artists: Optional[List['Artist']] = None
    cover: Optional['Cover'] = None
    release_date: Optional[str] = None
    trailer: Optional['AlbumTrailerStatus'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.album, self.release_date)
