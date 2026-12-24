from typing import Dict

from yandex_music import Client, JSONType, WaveBatch, WaveBatchError, WaveBatchItem


class TestWaveBatch:
    def test_expected_values(
        self, wave_batch: WaveBatch, wave_batch_item: WaveBatchItem, wave_batch_error: WaveBatchError
    ) -> None:
        assert wave_batch.waves == [wave_batch_item]
        assert wave_batch.errors == [wave_batch_error]

    def test_de_json_none(self, client: Client) -> None:
        assert WaveBatch.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveBatch.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, wave_batch_item: WaveBatchItem, wave_batch_error: WaveBatchError
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'waves': [wave_batch_item.to_dict()],
            'errors': [wave_batch_error.to_dict()],
        }

        result = WaveBatch.de_json(json_dict, client)

        assert result is not None
        assert result.waves == [wave_batch_item]
        assert result.errors == [wave_batch_error]

    def test_equality(self, wave_batch_item: WaveBatchItem, wave_batch_error: WaveBatchError) -> None:
        a = WaveBatch(waves=[wave_batch_item], errors=[wave_batch_error])
        b = WaveBatch(waves=[], errors=[wave_batch_error])
        c = WaveBatch(waves=[wave_batch_item], errors=[wave_batch_error])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
