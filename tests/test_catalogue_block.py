from typing import Dict

from yandex_music import CatalogueBlock, CatalogueBlockEntity, Client, JSONType


class TestCatalogueBlock:
    id = 'fake-id'
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'
    type = 'continue-listen'
    type_for_from = 'fake-type-for-from'
    view_all_url = 'https://example.com/view_all_url'
    view_all_url_scheme = 'https://example.com/view_all_url_scheme'

    def test_expected_values(
        self, catalogue_block: CatalogueBlock, catalogue_block_entity: CatalogueBlockEntity
    ) -> None:
        assert catalogue_block.id == self.id
        assert catalogue_block.title == self.title
        assert catalogue_block.description == self.description
        assert catalogue_block.type == self.type
        assert catalogue_block.type_for_from == self.type_for_from
        assert catalogue_block.view_all_url == self.view_all_url
        assert catalogue_block.view_all_url_scheme == self.view_all_url_scheme
        assert catalogue_block.entities == [catalogue_block_entity]

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueBlock.de_list([], client) == []

    def test_de_json_all(self, client: Client, catalogue_block_entity: CatalogueBlockEntity) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'type': self.type,
            'typeForFrom': self.type_for_from,
            'viewAllUrl': self.view_all_url,
            'viewAllUrlScheme': self.view_all_url_scheme,
            'entities': [catalogue_block_entity.to_dict()],
        }

        result = CatalogueBlock.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.description == self.description
        assert result.type == self.type
        assert result.type_for_from == self.type_for_from
        assert result.view_all_url == self.view_all_url
        assert result.view_all_url_scheme == self.view_all_url_scheme
        assert result.entities == [catalogue_block_entity]

    def test_equality(self) -> None:
        a = CatalogueBlock(id=self.id, type=self.type, title=self.title)
        b = CatalogueBlock(id=None, type=self.type, title=self.title)
        c = CatalogueBlock(id=self.id, type=self.type, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
