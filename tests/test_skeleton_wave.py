from typing import Dict

from yandex_music import Client, JSONType, SkeletonWave, Wave, WaveAgent, WaveColors


class TestSkeletonWave:
    title = 'Тестовая волна'
    header = 'Тестовый заголовок'
    station_id = 'genre:rock'
    seeds = ['genre:rock']
    animation_url = 'https://example.com/animation'
    background_image_url = 'example.com/background/%%'
    compact_image_url = 'example.com/compact/%%'

    def test_expected_values(
        self, skeleton_wave: SkeletonWave, wave_colors: WaveColors, wave_agent: WaveAgent, wave: Wave
    ) -> None:
        assert skeleton_wave.title == self.title
        assert skeleton_wave.header == self.header
        assert skeleton_wave.station_id == self.station_id
        assert skeleton_wave.seeds == self.seeds
        assert skeleton_wave.animation_url == self.animation_url
        assert skeleton_wave.background_image_url == self.background_image_url
        assert skeleton_wave.compact_image_url == self.compact_image_url
        assert skeleton_wave.colors == wave_colors
        assert skeleton_wave.agent == wave_agent
        assert skeleton_wave.wave == wave

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonWave.de_json({}, client) is None

    def test_de_json_all(self, client: Client, wave_colors: WaveColors, wave_agent: WaveAgent, wave: Wave) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'header': self.header,
            'stationId': self.station_id,
            'seeds': self.seeds,
            'animationUrl': self.animation_url,
            'backgroundImageUrl': self.background_image_url,
            'compactImageUrl': self.compact_image_url,
            'colors': wave_colors.to_dict(),
            'agent': wave_agent.to_dict(),
            'wave': wave.to_dict(),
        }

        result = SkeletonWave.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.header == self.header
        assert result.station_id == self.station_id
        assert result.seeds == self.seeds
        assert result.animation_url == self.animation_url
        assert result.background_image_url == self.background_image_url
        assert result.compact_image_url == self.compact_image_url
        assert result.colors == wave_colors
        assert result.agent == wave_agent
        assert result.wave == wave

    def test_equality(self, wave: Wave) -> None:
        a = SkeletonWave(station_id=self.station_id, seeds=self.seeds, wave=wave)
        b = SkeletonWave(station_id='other', seeds=self.seeds, wave=wave)
        c = SkeletonWave(station_id=self.station_id, seeds=self.seeds, wave=wave)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
