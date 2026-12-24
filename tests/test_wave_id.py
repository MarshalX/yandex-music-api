from typing import Dict

from yandex_music import Client, JSONType, WaveId


class TestWaveId:
    seeds = ['artist:12345', 'settingDiversity:discover']

    def test_expected_values(self, wave_id: WaveId) -> None:
        assert wave_id.seeds == self.seeds

    def test_de_json_none(self, client: Client) -> None:
        assert WaveId.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveId.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'seeds': self.seeds,
        }

        result = WaveId.de_json(json_dict, client)

        assert result is not None
        assert result.seeds == self.seeds

    def test_equality(self) -> None:
        a = WaveId(seeds=self.seeds)
        b = WaveId(seeds=['other'])
        c = WaveId(seeds=self.seeds)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
