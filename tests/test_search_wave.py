from typing import Dict

from yandex_music import Client, Id, JSONType, SearchWave, WaveAgent


class TestSearchWave:
    seeds = ['genre:rock']
    title = 'Рок'
    sub_title = 'Волна по жанру'
    color = '#123456'
    image = 'avatars.example.net/wave/%%'

    def test_expected_values(self, search_wave: SearchWave, id_: Id, wave_agent: WaveAgent) -> None:
        assert search_wave.id == id_
        assert search_wave.seeds == self.seeds
        assert search_wave.title == self.title
        assert search_wave.sub_title == self.sub_title
        assert search_wave.color == self.color
        assert search_wave.image == self.image
        assert search_wave.agent == wave_agent

    def test_de_json_none(self, client: Client) -> None:
        assert SearchWave.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchWave.de_list([], client) == []

    def test_de_json_all(self, client: Client, id_: Id, wave_agent: WaveAgent) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': id_.to_dict(),
            'seeds': self.seeds,
            'title': self.title,
            'subTitle': self.sub_title,
            'color': self.color,
            'image': self.image,
            'agent': wave_agent.to_dict(),
        }

        result = SearchWave.de_json(json_dict, client)

        assert result is not None
        assert result.id == id_
        assert result.seeds == self.seeds
        assert result.title == self.title
        assert result.sub_title == self.sub_title
        assert result.color == self.color
        assert result.image == self.image
        assert result.agent == wave_agent

    def test_equality(self, id_: Id, wave_agent: WaveAgent) -> None:
        a = SearchWave(
            id=id_,
            seeds=self.seeds,
            title=self.title,
            sub_title=self.sub_title,
            color=self.color,
            image=self.image,
            agent=wave_agent,
        )
        b = SearchWave(
            id=None,
            seeds=self.seeds,
            title=self.title,
            sub_title=self.sub_title,
            color=self.color,
            image=self.image,
            agent=wave_agent,
        )
        c = SearchWave(
            id=id_,
            seeds=self.seeds,
            title=self.title,
            sub_title=self.sub_title,
            color=self.color,
            image=self.image,
            agent=wave_agent,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
