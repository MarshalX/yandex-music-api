from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, Artist, ClientType, FeedPromotionPlaylist, JSONType, Pager


@model
class FeedPromotion(YandexMusicModel):
    """Класс, представляющий промо из ленты.

    Note:
        Известные значения поля `promotion_type`: `artists`, `playlists`, `ad`.

    Attributes:
        promo_id (:obj:`str`, optional): Уникальный идентификатор промо.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        heading (:obj:`str`, optional): Надпись над заголовком.
        category (:obj:`str`, optional): Категория.
        title_url (:obj:`str`, optional): Ссылка заголовка.
        subtitle_url (:obj:`str`, optional): Ссылка подзаголовка.
        description (:obj:`str`, optional): Описание.
        background (:obj:`str`, optional): Цвет фона.
        image_position (:obj:`str`, optional): Положение изображения.
        promotion_type (:obj:`str`, optional): Тип промо.
        start_date (:obj:`str`, optional): Дата начала.
        pager (:obj:`yandex_music.Pager`, optional): Пагинатор.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        albums (:obj:`list` из :obj:`yandex_music.Album`, optional): Альбомы.
        playlists (:obj:`list` из :obj:`yandex_music.FeedPromotionPlaylist`, optional): Плейлисты.
        tags (:obj:`list` из :obj:`JSONType`, optional): Теги. Тип элемента неизвестен: API возвращает пустой список.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    promo_id: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    heading: Optional[str] = None
    category: Optional[str] = None
    title_url: Optional[str] = None
    subtitle_url: Optional[str] = None
    description: Optional[str] = None
    background: Optional[str] = None
    image_position: Optional[str] = None
    promotion_type: Optional[str] = None
    start_date: Optional[str] = None
    pager: Optional['Pager'] = None
    artists: Optional[List['Artist']] = None
    albums: Optional[List['Album']] = None
    playlists: Optional[List['FeedPromotionPlaylist']] = None
    tags: Optional[List['JSONType']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.promo_id, self.title)
