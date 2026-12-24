from typing import Dict

from yandex_music import Client, JSONType, PromoCard, PromoCardButton, PromoCardWave


class TestPromoCard:
    cover_type = 'round'
    background_image_url = 'https://example.com/background_image_url'
    background_image_description = 'fake-background-image-description'
    button_accent_color = '#a1b2c3'

    def test_expected_values(
        self, promo_card: PromoCard, promo_card_button: PromoCardButton, promo_card_wave: PromoCardWave
    ) -> None:
        assert promo_card.cover_type == self.cover_type
        assert promo_card.background_image_url == self.background_image_url
        assert promo_card.background_image_description == self.background_image_description
        assert promo_card.button_accent_color == self.button_accent_color
        assert promo_card.custom_wave == promo_card_wave
        assert promo_card.action_button == promo_card_button

    def test_de_json_none(self, client: Client) -> None:
        assert PromoCard.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoCard.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, promo_card_button: PromoCardButton, promo_card_wave: PromoCardWave
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'coverType': self.cover_type,
            'backgroundImageUrl': self.background_image_url,
            'backgroundImageDescription': self.background_image_description,
            'buttonAccentColor': self.button_accent_color,
            'customWave': promo_card_wave.to_dict(),
            'actionButton': promo_card_button.to_dict(),
        }

        result = PromoCard.de_json(json_dict, client)

        assert result is not None
        assert result.cover_type == self.cover_type
        assert result.background_image_url == self.background_image_url
        assert result.background_image_description == self.background_image_description
        assert result.button_accent_color == self.button_accent_color
        assert result.custom_wave == promo_card_wave
        assert result.action_button == promo_card_button

    def test_equality(self) -> None:
        a = PromoCard(background_image_url=self.background_image_url, cover_type=self.cover_type)
        b = PromoCard(background_image_url=None, cover_type=self.cover_type)
        c = PromoCard(background_image_url=self.background_image_url, cover_type=self.cover_type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
