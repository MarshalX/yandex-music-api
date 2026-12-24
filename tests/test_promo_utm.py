from typing import Dict

from yandex_music import Client, JSONType, PromoUtm


class TestPromoUtm:
    utm_source = 'fake-utm-source'
    utm_medium = 'fake-utm-medium'
    utm_campaign = 'fake-utm-campaign'
    utm_group = 'fake-utm-group'
    utm_content = 'fake-utm-content'
    utm_term = 'fake-utm-term'

    def test_expected_values(self, promo_utm: PromoUtm) -> None:
        assert promo_utm.utm_source == self.utm_source
        assert promo_utm.utm_medium == self.utm_medium
        assert promo_utm.utm_campaign == self.utm_campaign
        assert promo_utm.utm_group == self.utm_group
        assert promo_utm.utm_content == self.utm_content
        assert promo_utm.utm_term == self.utm_term

    def test_de_json_none(self, client: Client) -> None:
        assert PromoUtm.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoUtm.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'utmSource': self.utm_source,
            'utmMedium': self.utm_medium,
            'utmCampaign': self.utm_campaign,
            'utmGroup': self.utm_group,
            'utmContent': self.utm_content,
            'utmTerm': self.utm_term,
        }

        result = PromoUtm.de_json(json_dict, client)

        assert result is not None
        assert result.utm_source == self.utm_source
        assert result.utm_medium == self.utm_medium
        assert result.utm_campaign == self.utm_campaign
        assert result.utm_group == self.utm_group
        assert result.utm_content == self.utm_content
        assert result.utm_term == self.utm_term

    def test_equality(self) -> None:
        a = PromoUtm(utm_source=self.utm_source, utm_medium=self.utm_medium, utm_campaign=self.utm_campaign)
        b = PromoUtm(utm_source=None, utm_medium=self.utm_medium, utm_campaign=self.utm_campaign)
        c = PromoUtm(utm_source=self.utm_source, utm_medium=self.utm_medium, utm_campaign=self.utm_campaign)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
