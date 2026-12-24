from typing import Dict

from yandex_music import CatalogueMenuItem, Client, JSONType


class TestCatalogueMenuItem:
    title = 'Тестовый заголовок'
    covers = ['https://example.com/covers']
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_menu_item: CatalogueMenuItem) -> None:
        assert catalogue_menu_item.title == self.title
        assert catalogue_menu_item.covers == self.covers
        assert catalogue_menu_item.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueMenuItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueMenuItem.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'covers': self.covers,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CatalogueMenuItem.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.covers == self.covers
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self) -> None:
        a = CatalogueMenuItem(title=self.title, block_entity_data_id=self.block_entity_data_id)
        b = CatalogueMenuItem(title=None, block_entity_data_id=self.block_entity_data_id)
        c = CatalogueMenuItem(title=self.title, block_entity_data_id=self.block_entity_data_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
