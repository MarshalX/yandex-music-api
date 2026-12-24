from typing import Dict

from yandex_music import CatalogueMenuTab, Client, JSONType


class TestCatalogueMenuTab:
    id = 'fake-id'
    title = 'Тестовый заголовок'
    type = 'fake-type'
    url = 'https://example.com/url'
    url_scheme = 'https://example.com/url_scheme'
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_menu_tab: CatalogueMenuTab) -> None:
        assert catalogue_menu_tab.id == self.id
        assert catalogue_menu_tab.title == self.title
        assert catalogue_menu_tab.type == self.type
        assert catalogue_menu_tab.url == self.url
        assert catalogue_menu_tab.url_scheme == self.url_scheme
        assert catalogue_menu_tab.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueMenuTab.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueMenuTab.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'type': self.type,
            'url': self.url,
            'urlScheme': self.url_scheme,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CatalogueMenuTab.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.type == self.type
        assert result.url == self.url
        assert result.url_scheme == self.url_scheme
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self) -> None:
        a = CatalogueMenuTab(id=self.id, title=self.title)
        b = CatalogueMenuTab(id=None, title=self.title)
        c = CatalogueMenuTab(id=self.id, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
