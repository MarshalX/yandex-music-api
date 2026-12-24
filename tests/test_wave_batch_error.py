from typing import Dict

from yandex_music import Client, JSONType, WaveBatchError, WaveId


class TestWaveBatchError:
    error = 'INVALID_SEEDS'

    def test_expected_values(self, wave_batch_error: WaveBatchError, wave_id: WaveId) -> None:
        assert wave_batch_error.wave_id == wave_id
        assert wave_batch_error.error == self.error

    def test_de_json_none(self, client: Client) -> None:
        assert WaveBatchError.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveBatchError.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave_id: WaveId) -> None:
        json_dict: Dict[str, JSONType] = {
            'waveId': wave_id.to_dict(),
            'error': self.error,
        }

        result = WaveBatchError.de_json(json_dict, client)

        assert result is not None
        assert result.wave_id == wave_id
        assert result.error == self.error

    def test_equality(self, wave_id: WaveId) -> None:
        a = WaveBatchError(wave_id=wave_id, error=self.error)
        b = WaveBatchError(wave_id=wave_id, error='other')
        c = WaveBatchError(wave_id=wave_id, error=self.error)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
