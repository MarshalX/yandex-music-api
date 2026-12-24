from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        Album,
        AlbumTrailerStatus,
        Artist,
        ChartPosition,
        ClientType,
        Cover,
        Playlist,
        SkeletonViewAllAction,
        Track,
    )


@model
class LandingItemData(YandexMusicModel):
    """Класс, представляющий данные элемента блока лендинга.

    Note:
        Набор заполненных полей зависит от типа элемента.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор подборки.
        title (:obj:`str`, optional): Заголовок подборки.
        description (:obj:`str`, optional): Описание персонального плейлиста.
        playlist_type (:obj:`str`, optional): Тип персонального плейлиста.
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители альбома.
        artist (:obj:`yandex_music.Artist`, optional): Исполнитель.
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        track (:obj:`yandex_music.Track`, optional): Трек.
        chart (:obj:`yandex_music.ChartPosition`, optional): Позиция в чарте.
        likes_count (:obj:`int`, optional): Количество лайков.
        track_count (:obj:`int`, optional): Количество треков.
        bookmate_option_required (:obj:`bool`, optional): Нужна ли опция Букмейта.
        trailer (:obj:`yandex_music.AlbumTrailerStatus`, optional): Доступность трейлера.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        covers (:obj:`list` из :obj:`yandex_music.Cover`, optional): Обложки подборки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    playlist_type: Optional[str] = None
    album: Optional['Album'] = None
    artists: Optional[List['Artist']] = None
    artist: Optional['Artist'] = None
    playlist: Optional['Playlist'] = None
    track: Optional['Track'] = None
    chart: Optional['ChartPosition'] = None
    likes_count: Optional[int] = None
    track_count: Optional[int] = None
    bookmate_option_required: Optional[bool] = None
    trailer: Optional['AlbumTrailerStatus'] = None
    action: Optional['SkeletonViewAllAction'] = None
    covers: Optional[List['Cover']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.title, self.album, self.artist, self.playlist, self.track)
