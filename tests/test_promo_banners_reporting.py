from typing import Dict

from yandex_music import Client, JSONType, PromoBannersReporting, PromoImpression


class TestPromoBannersReporting:
    def test_expected_values(
        self, promo_banners_reporting: PromoBannersReporting, promo_impression: PromoImpression
    ) -> None:
        assert promo_banners_reporting.block_render == promo_impression
        assert promo_banners_reporting.block_impression == promo_impression
        assert promo_banners_reporting.ad_impressions == promo_impression

    def test_de_json_none(self, client: Client) -> None:
        assert PromoBannersReporting.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoBannersReporting.de_list([], client) == []

    def test_de_json_all(self, client: Client, promo_impression: PromoImpression) -> None:
        json_dict: Dict[str, JSONType] = {
            'blockRender': promo_impression.to_dict(),
            'blockImpression': promo_impression.to_dict(),
            'adImpressions': promo_impression.to_dict(),
        }

        result = PromoBannersReporting.de_json(json_dict, client)

        assert result is not None
        assert result.block_render == promo_impression
        assert result.block_impression == promo_impression
        assert result.ad_impressions == promo_impression

    def test_equality(self, promo_impression: PromoImpression) -> None:
        a = PromoBannersReporting(
            block_render=promo_impression, block_impression=promo_impression, ad_impressions=promo_impression
        )
        b = PromoBannersReporting(block_render=None, block_impression=promo_impression, ad_impressions=promo_impression)
        c = PromoBannersReporting(
            block_render=promo_impression, block_impression=promo_impression, ad_impressions=promo_impression
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
