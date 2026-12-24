from typing import Dict

from yandex_music import Client, JSONType, LandingItemsWebMeta


class TestLandingItemsWebMeta:
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'

    def test_expected_values(self, landing_items_web_meta: LandingItemsWebMeta) -> None:
        assert landing_items_web_meta.title == self.title
        assert landing_items_web_meta.description == self.description

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItemsWebMeta.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LandingItemsWebMeta.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'description': self.description,
        }

        result = LandingItemsWebMeta.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.description == self.description

    def test_equality(self) -> None:
        a = LandingItemsWebMeta(title=self.title, description=self.description)
        b = LandingItemsWebMeta(title=None, description=self.description)
        c = LandingItemsWebMeta(title=self.title, description=self.description)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
