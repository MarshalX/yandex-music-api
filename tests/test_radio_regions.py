from typing import Dict

from yandex_music import Client, JSONType, RadioRegion, RadioRegions


class TestRadioRegions:
    def test_expected_values(self, radio_regions: RadioRegions, radio_region: RadioRegion) -> None:
        assert radio_regions.regions == [radio_region]

    def test_de_json_none(self, client: Client) -> None:
        assert RadioRegions.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RadioRegions.de_list([], client) == []

    def test_de_json_all(self, client: Client, radio_region: RadioRegion) -> None:
        json_dict: Dict[str, JSONType] = {
            'regions': [radio_region.to_dict()],
        }

        result = RadioRegions.de_json(json_dict, client)

        assert result is not None
        assert result.regions == [radio_region]

    def test_equality(self, radio_region: RadioRegion) -> None:
        a = RadioRegions(regions=[radio_region])
        b = RadioRegions(regions=[])
        c = RadioRegions(regions=[radio_region])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
