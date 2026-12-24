from typing import Dict

from yandex_music import Client, JSONType, SimilarEntityData, WaveBatchItem, WaveId


class TestWaveBatchItem:
    def test_expected_values(
        self, wave_batch_item: WaveBatchItem, wave_id: WaveId, similar_entity_data: SimilarEntityData
    ) -> None:
        assert wave_batch_item.wave_id == wave_id
        assert wave_batch_item.wave == similar_entity_data

    def test_de_json_none(self, client: Client) -> None:
        assert WaveBatchItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveBatchItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave_id: WaveId, similar_entity_data: SimilarEntityData) -> None:
        json_dict: Dict[str, JSONType] = {
            'waveId': wave_id.to_dict(),
            'wave': similar_entity_data.to_dict(),
        }

        result = WaveBatchItem.de_json(json_dict, client)

        assert result is not None
        assert result.wave_id == wave_id
        assert result.wave == similar_entity_data

    def test_equality(self, wave_id: WaveId, similar_entity_data: SimilarEntityData) -> None:
        a = WaveBatchItem(wave_id=wave_id, wave=similar_entity_data)
        b = WaveBatchItem(wave_id=None, wave=similar_entity_data)
        c = WaveBatchItem(wave_id=wave_id, wave=similar_entity_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
