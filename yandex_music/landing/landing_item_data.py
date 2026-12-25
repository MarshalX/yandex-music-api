from typing import TYPE_CHECKING, List, Optional

from typing_extensions import override

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        Album,
        AlbumTrailerStatus,
        Artist,
        ChartPosition,
        ClientType,
        Clip,
        Cover,
        JSONType,
        LandingItemStyle,
        Playlist,
        SkeletonViewAllAction,
        Track,
        Wave,
        WaveAgent,
        WaveRoom,
    )


@model
class LandingItemData(YandexMusicModel):
    """Класс, представляющий данные элемента блока лендинга.

    Note:
        Набор заполненных полей зависит от типа элемента.

        Обложки из `covers`, которые приходят строками, приводятся к :obj:`yandex_music.Cover` с заполненным `uri`.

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
        clip (:obj:`yandex_music.Clip`, optional): Клип.
        wave (:obj:`yandex_music.Wave`, optional): Волна.
        agent (:obj:`yandex_music.WaveAgent`, optional): Агент волны.
        room (:obj:`yandex_music.WaveRoom`, optional): Комната для совместного прослушивания волны.
        cover (:obj:`yandex_music.Cover`, optional): Обложка элемента.
        style (:obj:`yandex_music.LandingItemStyle`, optional): Оформление подборки.
        id_for_from (:obj:`str`, optional): Идентификатор персонального плейлиста для параметра `from`.
        notify (:obj:`bool`, optional): Есть ли у персонального плейлиста обновление.
        generated_playlist_type (:obj:`str`, optional): Тип сгенерированного плейлиста.
        release_date (:obj:`str`, optional): Дата релиза.
        presave_date (:obj:`str`, optional): Дата сохранения будущего релиза.
        milliseconds_until_release (:obj:`int`, optional): Время до релиза в миллисекундах.
        view_all_action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие «Показать все».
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
    clip: Optional['Clip'] = None
    wave: Optional['Wave'] = None
    agent: Optional['WaveAgent'] = None
    room: Optional['WaveRoom'] = None
    cover: Optional['Cover'] = None
    style: Optional['LandingItemStyle'] = None
    id_for_from: Optional[str] = None
    notify: Optional[bool] = None
    generated_playlist_type: Optional[str] = None
    release_date: Optional[str] = None
    presave_date: Optional[str] = None
    milliseconds_until_release: Optional[int] = None
    view_all_action: Optional['SkeletonViewAllAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.id,
            self.title,
            self.album,
            self.artist,
            self.playlist,
            self.track,
            self.clip,
            self.wave,
            self.room,
        )

    @classmethod
    @override
    def de_json(cls, data: 'JSONType', client: 'ClientType') -> Optional['LandingItemData']:
        """Десериализация объекта.

        Args:
            data (:obj:`dict`): Поля и значения десериализуемого объекта.
            client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.LandingItemData`: Данные элемента блока лендинга.
        """
        if not cls.is_dict_model_data(data):
            return None

        cls_data = cls.cleanup_data(data, client)
        covers = cls_data.get('covers')
        if isinstance(covers, list):
            cls_data['covers'] = [{'uri': cover} if isinstance(cover, str) else cover for cover in covers]

        return cls.construct(cls.de_nested(cls_data, client), client)
