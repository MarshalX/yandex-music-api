from typing import Dict

from yandex_music import CatalogueBanner, Client, JSONType


class TestCatalogueBanner:
    text = 'Тестовый текст'
    button_text = 'Тестовый текст'
    url = 'https://example.com/url'
    url_scheme = 'https://example.com/url_scheme'
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_banner: CatalogueBanner) -> None:
        assert catalogue_banner.text == self.text
        assert catalogue_banner.button_text == self.button_text
        assert catalogue_banner.url == self.url
        assert catalogue_banner.url_scheme == self.url_scheme
        assert catalogue_banner.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueBanner.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueBanner.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'buttonText': self.button_text,
            'url': self.url,
            'urlScheme': self.url_scheme,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CatalogueBanner.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.button_text == self.button_text
        assert result.url == self.url
        assert result.url_scheme == self.url_scheme
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self) -> None:
        a = CatalogueBanner(text=self.text, url=self.url)
        b = CatalogueBanner(text=None, url=self.url)
        c = CatalogueBanner(text=self.text, url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
