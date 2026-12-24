from typing import Dict

from yandex_music import Client, JSONType, PromoPlaybackParams, PromoUtm


class TestPromoPlaybackParams:
    yclid = 'fake-yclid'

    def test_expected_values(self, promo_playback_params: PromoPlaybackParams, promo_utm: PromoUtm) -> None:
        assert promo_playback_params.yclid == self.yclid
        assert promo_playback_params.utm == promo_utm

    def test_de_json_none(self, client: Client) -> None:
        assert PromoPlaybackParams.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoPlaybackParams.de_list([], client) == []

    def test_de_json_all(self, client: Client, promo_utm: PromoUtm) -> None:
        json_dict: Dict[str, JSONType] = {
            'yclid': self.yclid,
            'utm': promo_utm.to_dict(),
        }

        result = PromoPlaybackParams.de_json(json_dict, client)

        assert result is not None
        assert result.yclid == self.yclid
        assert result.utm == promo_utm

    def test_equality(self, promo_utm: PromoUtm) -> None:
        a = PromoPlaybackParams(yclid=self.yclid, utm=promo_utm)
        b = PromoPlaybackParams(yclid=None, utm=promo_utm)
        c = PromoPlaybackParams(yclid=self.yclid, utm=promo_utm)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
