from typing import Dict

from yandex_music import CatalogueCategory, Client, JSONType


class TestCatalogueCategory:
    category_id = 'fake-category-id'
    title = 'Тестовый заголовок'
    url = 'https://example.com/url'
    url_scheme = 'https://example.com/url_scheme'
    text_color = '#a1b2c3'
    text_background_color = '#a1b2c3'
    background_image_uri = 'https://example.com/background_image_uri'
    has_background_image_text = True
    voice_title = 'Тестовый текст'
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_category: CatalogueCategory) -> None:
        assert catalogue_category.category_id == self.category_id
        assert catalogue_category.title == self.title
        assert catalogue_category.url == self.url
        assert catalogue_category.url_scheme == self.url_scheme
        assert catalogue_category.text_color == self.text_color
        assert catalogue_category.text_background_color == self.text_background_color
        assert catalogue_category.background_image_uri == self.background_image_uri
        assert catalogue_category.has_background_image_text is self.has_background_image_text
        assert catalogue_category.voice_title == self.voice_title
        assert catalogue_category.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueCategory.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueCategory.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'categoryId': self.category_id,
            'title': self.title,
            'url': self.url,
            'urlScheme': self.url_scheme,
            'textColor': self.text_color,
            'textBackgroundColor': self.text_background_color,
            'backgroundImageUri': self.background_image_uri,
            'hasBackgroundImageText': self.has_background_image_text,
            'voiceTitle': self.voice_title,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CatalogueCategory.de_json(json_dict, client)

        assert result is not None
        assert result.category_id == self.category_id
        assert result.title == self.title
        assert result.url == self.url
        assert result.url_scheme == self.url_scheme
        assert result.text_color == self.text_color
        assert result.text_background_color == self.text_background_color
        assert result.background_image_uri == self.background_image_uri
        assert result.has_background_image_text is self.has_background_image_text
        assert result.voice_title == self.voice_title
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self) -> None:
        a = CatalogueCategory(category_id=self.category_id, title=self.title)
        b = CatalogueCategory(category_id=None, title=self.title)
        c = CatalogueCategory(category_id=self.category_id, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
