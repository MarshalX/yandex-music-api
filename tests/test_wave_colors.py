from typing import Dict

from yandex_music import Client, JSONType, WaveColors


class TestWaveColors:
    average = '#112233'
    wave_text = '#FFEEDD'

    def test_expected_values(self, wave_colors: WaveColors) -> None:
        assert wave_colors.average == self.average
        assert wave_colors.wave_text == self.wave_text

    def test_de_json_none(self, client: Client) -> None:
        assert WaveColors.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveColors.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'average': self.average,
            'waveText': self.wave_text,
        }

        result = WaveColors.de_json(json_dict, client)

        assert result is not None
        assert result.average == self.average
        assert result.wave_text == self.wave_text

    def test_equality(self) -> None:
        a = WaveColors(average=self.average, wave_text=self.wave_text)
        b = WaveColors(average='other', wave_text=self.wave_text)
        c = WaveColors(average=self.average, wave_text=self.wave_text)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
