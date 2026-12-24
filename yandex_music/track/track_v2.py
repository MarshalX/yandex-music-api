from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, Artist, ClientType, Cover, Fade


@model
class TrackV2(YandexMusicModel):
    """Класс, представляющий трек в сокращённом виде.

    Note:
        Известные значения поля `type`: `music`, `podcast-episode`, `fairy-tale`.

        Известные значения поля `lyrics_availability`: `SYNC`, `TEXT`, `NONE`.

        Полная информация о треке есть в :class:`yandex_music.Track`.

    Attributes:
        id (:obj:`str`): Уникальный идентификатор.
        real_id (:obj:`str`, optional): Уникальный идентификатор трека, которым заменён исходный.
        title (:obj:`str`, optional): Название.
        version_title (:obj:`str`, optional): Дополнение к названию.
        type (:obj:`str`, optional): Тип трека.
        playable (:obj:`bool`, optional): Доступен ли для прослушивания.
        duration_ms (:obj:`int`, optional): Длительность в миллисекундах.
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        artist_cutout_cover (:obj:`yandex_music.Cover`, optional): Изображение исполнителя с вырезанным фоном.
        fade (:obj:`yandex_music.Fade`, optional): Точки плавного перехода.
        lyrics_availability (:obj:`str`, optional): Доступность текста.
        available_for_options (:obj:`list` из :obj:`str`, optional): Возможные опции для трека.
        disclaimers (:obj:`list` из :obj:`str`, optional): Дисклеймеры.
        child_content (:obj:`bool`, optional): Детский ли контент.
        remember_position (:obj:`bool`, optional): Запоминать ли позицию прослушивания.
        has_trailer (:obj:`bool`, optional): Есть ли трейлер.
        track_source (:obj:`str`, optional): Источник трека.
        pub_date (:obj:`str`, optional): Дата публикации выпуска подкаста.
        background_video_id (:obj:`str`, optional): Уникальный идентификатор фонового видео.
        ugc_artist_name (:obj:`str`, optional): Имя исполнителя собственного трека.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: str
    real_id: Optional[str] = None
    title: Optional[str] = None
    version_title: Optional[str] = None
    type: Optional[str] = None
    playable: Optional[bool] = None
    duration_ms: Optional[int] = None
    album: Optional['Album'] = None
    artists: Optional[List['Artist']] = None
    cover: Optional['Cover'] = None
    artist_cutout_cover: Optional['Cover'] = None
    fade: Optional['Fade'] = None
    lyrics_availability: Optional[str] = None
    available_for_options: Optional[List[str]] = None
    disclaimers: Optional[List[str]] = None
    child_content: Optional[bool] = None
    remember_position: Optional[bool] = None
    has_trailer: Optional[bool] = None
    track_source: Optional[str] = None
    pub_date: Optional[str] = None
    background_video_id: Optional[str] = None
    ugc_artist_name: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)
