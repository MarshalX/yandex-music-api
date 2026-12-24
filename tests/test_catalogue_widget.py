from typing import Dict

from yandex_music import CatalogueWidget, Client, JSONType


class TestCatalogueWidget:
    type = 'fake-type'
    title = 'Тестовый заголовок'
    subtitle = 'Тестовый подзаголовок'
    text = 'Тестовый текст'
    image_path = 'fake-image-path'
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_widget: CatalogueWidget) -> None:
        assert catalogue_widget.type == self.type
        assert catalogue_widget.title == self.title
        assert catalogue_widget.subtitle == self.subtitle
        assert catalogue_widget.text == self.text
        assert catalogue_widget.image_path == self.image_path
        assert catalogue_widget.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CatalogueWidget.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CatalogueWidget.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'title': self.title,
            'subtitle': self.subtitle,
            'text': self.text,
            'imagePath': self.image_path,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CatalogueWidget.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.text == self.text
        assert result.image_path == self.image_path
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self) -> None:
        a = CatalogueWidget(type=self.type, title=self.title)
        b = CatalogueWidget(type=None, title=self.title)
        c = CatalogueWidget(type=self.type, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
