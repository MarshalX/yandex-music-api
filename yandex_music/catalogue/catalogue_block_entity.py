from typing import TYPE_CHECKING, Optional, Union

from typing_extensions import override

from yandex_music import (
    Album,
    AlbumChartItem,
    CatalogueBanner,
    CatalogueCategory,
    CatalogueMenuItem,
    CatalogueMenuTab,
    CataloguePromotion,
    CatalogueStation,
    CatalogueWidget,
    Playlist,
    YandexMusicModel,
)
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, JSONType, MapTypeToDeJson

_TYPE_TO_DE_JSON_DEF: 'MapTypeToDeJson' = {
    'album': Album.de_json,
    'album-chart-item': AlbumChartItem.de_json,
    'bookmate-banner-entity': CatalogueBanner.de_json,
    'category': CatalogueCategory.de_json,
    'client-widget': CatalogueWidget.de_json,
    'menu-item-album': CatalogueMenuItem.de_json,
    'menu-item-playlist': CatalogueMenuItem.de_json,
    'menu-tab-entity': CatalogueMenuTab.de_json,
    'my-bookshelf': CatalogueMenuItem.de_json,
    'new-episodes': CatalogueMenuItem.de_json,
    'playlist': Playlist.de_json,
    'promotion': CataloguePromotion.de_json,
    'station': CatalogueStation.de_json,
}


@model
class CatalogueBlockEntity(YandexMusicModel):
    """Класс, представляющий содержимое блока каталога.

    Note:
        В зависимости от поля `type`, в поле `data` будет объект соответствующего типа.
        Для неизвестного типа поле `data` равно :obj:`None`.

        Известные значения поля `type`: `album`, `album-chart-item`, `bookmate-banner-entity`, `category`,
        `client-widget`, `menu-item-album`, `menu-item-playlist`, `menu-tab-entity`, `my-bookshelf`, `new-episodes`,
        `playlist`, `promotion`, `station`.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор содержимого.
        type (:obj:`str`, optional): Тип содержимого.
        data (:obj:`yandex_music.Album` | :obj:`yandex_music.AlbumChartItem` | :obj:`yandex_music.CatalogueBanner` |
            :obj:`yandex_music.CatalogueCategory` | :obj:`yandex_music.CatalogueMenuItem` |
            :obj:`yandex_music.CatalogueMenuTab` | :obj:`yandex_music.CataloguePromotion` |
            :obj:`yandex_music.CatalogueStation` | :obj:`yandex_music.CatalogueWidget` |
            :obj:`yandex_music.Playlist`, optional): Содержимое.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    data: Optional[
        Union[
            'Album',
            'AlbumChartItem',
            'CatalogueBanner',
            'CatalogueCategory',
            'CatalogueMenuItem',
            'CatalogueMenuTab',
            'CataloguePromotion',
            'CatalogueStation',
            'CatalogueWidget',
            'Playlist',
        ]
    ] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type, self.data)

    @classmethod
    @override
    def de_json(cls, data: 'JSONType', client: 'ClientType') -> Optional['CatalogueBlockEntity']:
        """Десериализация объекта.

        Args:
            data (:obj:`dict`): Поля и значения десериализуемого объекта.
            client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.

        Returns:
            :obj:`yandex_music.CatalogueBlockEntity`: Содержимое блока каталога.
        """
        if not cls.is_dict_model_data(data):
            return None

        cls_data = cls.cleanup_data(data, client)

        type_ = cls_data.get('type')
        raw_data = cls_data.pop('data', None)
        if isinstance(type_, str) and type_ in _TYPE_TO_DE_JSON_DEF:
            cls_data['data'] = _TYPE_TO_DE_JSON_DEF[type_](raw_data, client)

        return cls.construct(cls_data, client)
