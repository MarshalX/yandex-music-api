from typing import Dict

from yandex_music import CataloguePromotion, Client, JSONType


class TestCataloguePromotion:
    promo_id = 'fake-promo-id'
    title = 'Тестовый заголовок'
    subtitle = 'Тестовый подзаголовок'
    heading = 'Тестовый текст'
    url = 'https://example.com/url'
    url_scheme = 'https://example.com/url_scheme'
    image = 'https://example.com/image'
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(self, catalogue_promotion: CataloguePromotion) -> None:
        assert catalogue_promotion.promo_id == self.promo_id
        assert catalogue_promotion.title == self.title
        assert catalogue_promotion.subtitle == self.subtitle
        assert catalogue_promotion.heading == self.heading
        assert catalogue_promotion.url == self.url
        assert catalogue_promotion.url_scheme == self.url_scheme
        assert catalogue_promotion.image == self.image
        assert catalogue_promotion.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert CataloguePromotion.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CataloguePromotion.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'promoId': self.promo_id,
            'title': self.title,
            'subtitle': self.subtitle,
            'heading': self.heading,
            'url': self.url,
            'urlScheme': self.url_scheme,
            'image': self.image,
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = CataloguePromotion.de_json(json_dict, client)

        assert result is not None
        assert result.promo_id == self.promo_id
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.heading == self.heading
        assert result.url == self.url
        assert result.url_scheme == self.url_scheme
        assert result.image == self.image
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self) -> None:
        a = CataloguePromotion(promo_id=self.promo_id, title=self.title)
        b = CataloguePromotion(promo_id=None, title=self.title)
        c = CataloguePromotion(promo_id=self.promo_id, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
