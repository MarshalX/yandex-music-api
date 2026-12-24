from typing import Dict

from yandex_music import Client, JSONType, WaveAgent, WaveButton, WaveColors


class TestWaveButton:
    title = 'Тестовая кнопка'
    header = 'Тестовая волна по коллекции'
    animation_url = 'https://example.com/button-animation'
    background_image_url = 'example.com/button-background/%%'
    station_id = 'personal:collection'
    seeds = ['personal:collection']

    def test_expected_values(self, wave_button: WaveButton, wave_colors: WaveColors, wave_agent: WaveAgent) -> None:
        assert wave_button.title == self.title
        assert wave_button.header == self.header
        assert wave_button.animation_url == self.animation_url
        assert wave_button.background_image_url == self.background_image_url
        assert wave_button.station_id == self.station_id
        assert wave_button.seeds == self.seeds
        assert wave_button.colors == wave_colors
        assert wave_button.agent == wave_agent

    def test_de_json_none(self, client: Client) -> None:
        assert WaveButton.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveButton.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave_colors: WaveColors, wave_agent: WaveAgent) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'header': self.header,
            'animationUrl': self.animation_url,
            'backgroundImageUrl': self.background_image_url,
            'stationId': self.station_id,
            'seeds': self.seeds,
            'colors': wave_colors.to_dict(),
            'agent': wave_agent.to_dict(),
        }

        result = WaveButton.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.header == self.header
        assert result.animation_url == self.animation_url
        assert result.background_image_url == self.background_image_url
        assert result.station_id == self.station_id
        assert result.seeds == self.seeds
        assert result.colors == wave_colors
        assert result.agent == wave_agent

    def test_equality(self) -> None:
        a = WaveButton(station_id=self.station_id, seeds=self.seeds)
        b = WaveButton(station_id='other', seeds=self.seeds)
        c = WaveButton(station_id=self.station_id, seeds=self.seeds)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
