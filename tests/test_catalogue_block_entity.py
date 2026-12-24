from typing import Dict, Union

import pytest

from yandex_music import (
    Album,
    AlbumChartItem,
    CatalogueBanner,
    CatalogueBlockEntity,
    CatalogueCategory,
    CatalogueMenuItem,
    CatalogueMenuTab,
    CataloguePromotion,
    CatalogueStation,
    CatalogueWidget,
    Client,
    JSONType,
    Playlist,
)

EntityData = Union[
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
]


@pytest.fixture(scope='module')
def entities_data(
    album: Album,
    album_chart_item: AlbumChartItem,
    catalogue_banner: CatalogueBanner,
    catalogue_category: CatalogueCategory,
    catalogue_menu_item: CatalogueMenuItem,
    catalogue_menu_tab: CatalogueMenuTab,
    catalogue_promotion: CataloguePromotion,
    catalogue_station: CatalogueStation,
    catalogue_widget: CatalogueWidget,
    playlist: Playlist,
) -> Dict[str, EntityData]:
    return {
        'album': album,
        'album-chart-item': album_chart_item,
        'bookmate-banner-entity': catalogue_banner,
        'category': catalogue_category,
        'client-widget': catalogue_widget,
        'menu-item-album': catalogue_menu_item,
        'menu-item-playlist': catalogue_menu_item,
        'menu-tab-entity': catalogue_menu_tab,
        'my-bookshelf': catalogue_menu_item,
        'new-episodes': catalogue_menu_item,
        'playlist': playlist,
        'promotion': catalogue_promotion,
        'station': catalogue_station,
    }


class TestCatalogueBlockEntity:
    id = 'fake-entity-id'
    type = 'category'

    def test_expected_values(
        self, catalogue_block_entity: CatalogueBlockEntity, catalogue_category: CatalogueCategory
    ) -> None:
        assert catalogue_block_entity.id == self.id
        assert catalogue_block_entity.type == self.type
        assert catalogue_block_entity.data == catalogue_category

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueBlockEntity.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueBlockEntity.de_list([], client) == []

    def test_de_json_all(self, client: Client, entities_data: Dict[str, EntityData]) -> None:
        for type_, data in entities_data.items():
            json_dict: Dict[str, JSONType] = {'id': self.id, 'type': type_, 'data': data.to_dict()}

            result = CatalogueBlockEntity.de_json(json_dict, client)

            assert result is not None
            assert result.id == self.id
            assert result.type == type_
            assert isinstance(result.data, data.__class__)
            assert result.data == data

    def test_de_json_unknown_type(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'id': self.id, 'type': 'other', 'data': {'title': 'Тестовый заголовок'}}

        result = CatalogueBlockEntity.de_json(json_dict, client)

        assert result is not None
        assert result.type == 'other'
        assert result.data is None

    def test_equality(self, catalogue_category: CatalogueCategory) -> None:
        a = CatalogueBlockEntity(id=self.id, type=self.type, data=catalogue_category)
        b = CatalogueBlockEntity(id='other', type=self.type, data=catalogue_category)
        c = CatalogueBlockEntity(id=self.id, type=self.type, data=catalogue_category)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
