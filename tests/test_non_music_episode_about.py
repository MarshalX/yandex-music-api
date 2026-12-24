from typing import Dict

from yandex_music import Client, JSONType, NonMusicEpisodeAbout


class TestNonMusicEpisodeAbout:
    short_description = 'fake-short-description'

    def test_expected_values(self, non_music_episode_about: NonMusicEpisodeAbout) -> None:
        assert non_music_episode_about.short_description == self.short_description

    def test_de_json_none(self, client: Client) -> None:
        assert NonMusicEpisodeAbout.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert NonMusicEpisodeAbout.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'shortDescription': self.short_description,
        }

        result = NonMusicEpisodeAbout.de_json(json_dict, client)

        assert result is not None
        assert result.short_description == self.short_description

    def test_equality(self) -> None:
        a = NonMusicEpisodeAbout(short_description=self.short_description)
        b = NonMusicEpisodeAbout(short_description=None)
        c = NonMusicEpisodeAbout(short_description=self.short_description)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
