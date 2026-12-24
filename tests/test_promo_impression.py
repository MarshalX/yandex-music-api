from typing import Dict

from yandex_music import Client, JSONType, PromoImpression


class TestPromoImpression:
    url = 'https://example.com/url'
    time_ms = 17

    def test_expected_values(self, promo_impression: PromoImpression) -> None:
        assert promo_impression.url == self.url
        assert promo_impression.time_ms == self.time_ms

    def test_de_json_none(self, client: Client) -> None:
        assert PromoImpression.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoImpression.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'url': self.url,
            'timeMs': self.time_ms,
        }

        result = PromoImpression.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url
        assert result.time_ms == self.time_ms

    def test_equality(self) -> None:
        a = PromoImpression(url=self.url, time_ms=self.time_ms)
        b = PromoImpression(url=None, time_ms=self.time_ms)
        c = PromoImpression(url=self.url, time_ms=self.time_ms)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
