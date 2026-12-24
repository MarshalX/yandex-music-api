from typing import Dict

from yandex_music import Client, JSONType, SearchBestWave, WaveAgent, WaveColors


class TestSearchBestWave:
    title = 'Рок'
    header = 'Моя волна'
    station_id = 'genre:rock'
    seeds = ['genre:rock']
    animation_url = 'https://example.net/animation.json'
    background_image_url = 'https://example.net/background.png'
    image_url = 'https://example.net/image.png'
    compact_image_url = 'https://example.net/compact.png'

    def test_expected_values(
        self, search_best_wave: SearchBestWave, wave_colors: WaveColors, wave_agent: WaveAgent
    ) -> None:
        assert search_best_wave.title == self.title
        assert search_best_wave.header == self.header
        assert search_best_wave.station_id == self.station_id
        assert search_best_wave.seeds == self.seeds
        assert search_best_wave.animation_url == self.animation_url
        assert search_best_wave.background_image_url == self.background_image_url
        assert search_best_wave.image_url == self.image_url
        assert search_best_wave.compact_image_url == self.compact_image_url
        assert search_best_wave.colors == wave_colors
        assert search_best_wave.agent == wave_agent

    def test_de_json_none(self, client: Client) -> None:
        assert SearchBestWave.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchBestWave.de_list([], client) == []

    def test_de_json_all(self, client: Client, wave_colors: WaveColors, wave_agent: WaveAgent) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'header': self.header,
            'stationId': self.station_id,
            'seeds': self.seeds,
            'animationUrl': self.animation_url,
            'backgroundImageUrl': self.background_image_url,
            'imageUrl': self.image_url,
            'compactImageUrl': self.compact_image_url,
            'colors': wave_colors.to_dict(),
            'agent': wave_agent.to_dict(),
        }

        result = SearchBestWave.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.header == self.header
        assert result.station_id == self.station_id
        assert result.seeds == self.seeds
        assert result.animation_url == self.animation_url
        assert result.background_image_url == self.background_image_url
        assert result.image_url == self.image_url
        assert result.compact_image_url == self.compact_image_url
        assert result.colors == wave_colors
        assert result.agent == wave_agent

    def test_equality(self) -> None:
        a = SearchBestWave(
            title=self.title,
            header=self.header,
            station_id=self.station_id,
            seeds=self.seeds,
            animation_url=self.animation_url,
            background_image_url=self.background_image_url,
            image_url=self.image_url,
            compact_image_url=self.compact_image_url,
        )
        b = SearchBestWave(
            title='other',
            header=self.header,
            station_id=self.station_id,
            seeds=self.seeds,
            animation_url=self.animation_url,
            background_image_url=self.background_image_url,
            image_url=self.image_url,
            compact_image_url=self.compact_image_url,
        )
        c = SearchBestWave(
            title=self.title,
            header=self.header,
            station_id=self.station_id,
            seeds=self.seeds,
            animation_url=self.animation_url,
            background_image_url=self.background_image_url,
            image_url=self.image_url,
            compact_image_url=self.compact_image_url,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
