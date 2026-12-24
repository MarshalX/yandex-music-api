from typing import Dict

from yandex_music import Client, JSONType, PromoBannerReporting


class TestPromoBannerReporting:
    click_url = 'https://example.com/click_url'

    def test_expected_values(self, promo_banner_reporting: PromoBannerReporting) -> None:
        assert promo_banner_reporting.click_url == self.click_url

    def test_de_json_none(self, client: Client) -> None:
        assert PromoBannerReporting.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoBannerReporting.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'clickUrl': self.click_url,
        }

        result = PromoBannerReporting.de_json(json_dict, client)

        assert result is not None
        assert result.click_url == self.click_url

    def test_equality(self) -> None:
        a = PromoBannerReporting(click_url=self.click_url)
        b = PromoBannerReporting(click_url=None)
        c = PromoBannerReporting(click_url=self.click_url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
