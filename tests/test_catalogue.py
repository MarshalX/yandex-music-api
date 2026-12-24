from typing import Dict

from yandex_music import Catalogue, CatalogueBlock, Client, JSONType


class TestCatalogue:
    title = 'Тестовый заголовок'
    rup_enabled = True

    def test_expected_values(self, catalogue: Catalogue, catalogue_block: CatalogueBlock) -> None:
        assert catalogue.title == self.title
        assert catalogue.blocks == [catalogue_block]
        assert catalogue.rup_enabled is self.rup_enabled

    def test_de_json_none(self, client: Client) -> None:
        assert Catalogue.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Catalogue.de_list([], client) == []

    def test_de_json_all(self, client: Client, catalogue_block: CatalogueBlock) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'blocks': [catalogue_block.to_dict()],
            'rupEnabled': self.rup_enabled,
        }

        result = Catalogue.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.blocks == [catalogue_block]
        assert result.rup_enabled is self.rup_enabled

    def test_equality(self, catalogue_block: CatalogueBlock) -> None:
        a = Catalogue(title=self.title, blocks=[catalogue_block])
        b = Catalogue(title=None, blocks=[catalogue_block])
        c = Catalogue(title=self.title, blocks=[catalogue_block])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
