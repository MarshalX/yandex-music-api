from typing import Dict

from yandex_music import Client, JSONType, PromoBanner, PromoBanners, PromoBannersReporting


class TestPromoBanners:
    def test_expected_values(
        self, promo_banners: PromoBanners, promo_banner: PromoBanner, promo_banners_reporting: PromoBannersReporting
    ) -> None:
        assert promo_banners.album_banners == [promo_banner]
        assert promo_banners.reporting == promo_banners_reporting

    def test_de_json_none(self, client: Client) -> None:
        assert PromoBanners.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoBanners.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, promo_banner: PromoBanner, promo_banners_reporting: PromoBannersReporting
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'albumBanners': [promo_banner.to_dict()],
            'reporting': promo_banners_reporting.to_dict(),
        }

        result = PromoBanners.de_json(json_dict, client)

        assert result is not None
        assert result.album_banners == [promo_banner]
        assert result.reporting == promo_banners_reporting

    def test_equality(self, promo_banner: PromoBanner, promo_banners_reporting: PromoBannersReporting) -> None:
        a = PromoBanners(album_banners=[promo_banner], reporting=promo_banners_reporting)
        b = PromoBanners(album_banners=None, reporting=promo_banners_reporting)
        c = PromoBanners(album_banners=[promo_banner], reporting=promo_banners_reporting)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
