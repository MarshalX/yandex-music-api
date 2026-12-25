from typing import Dict

from yandex_music import AfterTrackAdParams, Client, JSONType


class TestAfterTrackAdParams:
    partner_id = '12345'
    video_partner_id = '67890'
    category_id = '0'
    page_ref = 'https://example.com'
    target_ref = 'https://example.com/target'
    other_params = 'user:100500'
    ad_volume = -5

    def test_expected_values(self, after_track_ad_params: AfterTrackAdParams) -> None:
        assert after_track_ad_params.partner_id == self.partner_id
        assert after_track_ad_params.video_partner_id == self.video_partner_id
        assert after_track_ad_params.category_id == self.category_id
        assert after_track_ad_params.page_ref == self.page_ref
        assert after_track_ad_params.target_ref == self.target_ref
        assert after_track_ad_params.other_params == self.other_params
        assert after_track_ad_params.ad_volume == self.ad_volume

    def test_de_json_none(self, client: Client) -> None:
        assert AfterTrackAdParams.de_json({}, client) is None

    def test_de_json_all(self, client: Client, after_track_ad_params: AfterTrackAdParams) -> None:
        json_dict: Dict[str, JSONType] = {
            'partnerId': self.partner_id,
            'videoPartnerId': self.video_partner_id,
            'categoryId': self.category_id,
            'pageRef': self.page_ref,
            'targetRef': self.target_ref,
            'otherParams': self.other_params,
            'adVolume': self.ad_volume,
        }

        result = AfterTrackAdParams.de_json(json_dict, client)

        assert result is not None
        assert result == after_track_ad_params
        assert result.to_dict() == after_track_ad_params.to_dict()

    def test_equality(self) -> None:
        a = AfterTrackAdParams(partner_id=self.partner_id)
        b = AfterTrackAdParams(partner_id=None)
        c = AfterTrackAdParams(partner_id=self.partner_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
