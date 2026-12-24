from typing import Dict

from yandex_music import Client, JSONType, RadioRegion, RadioUserRegion


class TestRadioUserRegion:
    def test_expected_values(self, radio_user_region: RadioUserRegion, radio_region: RadioRegion) -> None:
        assert radio_user_region.region == radio_region

    def test_de_json_none(self, client: Client) -> None:
        assert RadioUserRegion.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RadioUserRegion.de_list([], client) == []

    def test_de_json_all(self, client: Client, radio_region: RadioRegion) -> None:
        json_dict: Dict[str, JSONType] = {
            'region': radio_region.to_dict(),
        }

        result = RadioUserRegion.de_json(json_dict, client)

        assert result is not None
        assert result.region == radio_region

    def test_equality(self, radio_region: RadioRegion) -> None:
        a = RadioUserRegion(region=radio_region)
        b = RadioUserRegion(region=None)
        c = RadioUserRegion(region=radio_region)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
