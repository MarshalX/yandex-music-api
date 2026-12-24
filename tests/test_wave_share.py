from typing import Dict

from yandex_music import Client, JSONType, SimilarEntityData, WaveShare


class TestWaveShare:
    def test_expected_values(self, wave_share: WaveShare, similar_entity_data: SimilarEntityData) -> None:
        assert wave_share.data == similar_entity_data

    def test_de_json_none(self, client: Client) -> None:
        assert WaveShare.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveShare.de_list([], client) == []

    def test_de_json_all(self, client: Client, similar_entity_data: SimilarEntityData) -> None:
        json_dict: Dict[str, JSONType] = {
            'data': similar_entity_data.to_dict(),
        }

        result = WaveShare.de_json(json_dict, client)

        assert result is not None
        assert result.data == similar_entity_data

    def test_equality(self, similar_entity_data: SimilarEntityData) -> None:
        a = WaveShare(data=similar_entity_data)
        b = WaveShare(data=None)
        c = WaveShare(data=similar_entity_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
