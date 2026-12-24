from typing import Dict

from yandex_music import Client, JSONType, PromoCardButton


class TestPromoCardButton:
    title = 'Тестовый заголовок'
    cover_url = 'https://example.com/cover_url'
    deeplink = 'yandexmusic://example'

    def test_expected_values(self, promo_card_button: PromoCardButton) -> None:
        assert promo_card_button.title == self.title
        assert promo_card_button.cover_url == self.cover_url
        assert promo_card_button.deeplink == self.deeplink

    def test_de_json_none(self, client: Client) -> None:
        assert PromoCardButton.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoCardButton.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'coverUrl': self.cover_url,
            'deeplink': self.deeplink,
        }

        result = PromoCardButton.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.cover_url == self.cover_url
        assert result.deeplink == self.deeplink

    def test_equality(self) -> None:
        a = PromoCardButton(title=self.title, deeplink=self.deeplink)
        b = PromoCardButton(title=None, deeplink=self.deeplink)
        c = PromoCardButton(title=self.title, deeplink=self.deeplink)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
