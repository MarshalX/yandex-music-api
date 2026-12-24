from typing import Dict

from yandex_music import Client, JSONType, NonMusicAboutArtist


class TestNonMusicAboutArtist:
    name = 'Тестовый текст'

    def test_expected_values(self, non_music_about_artist: NonMusicAboutArtist) -> None:
        assert non_music_about_artist.name == self.name

    def test_de_json_none(self, client: Client) -> None:
        assert NonMusicAboutArtist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert NonMusicAboutArtist.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'name': self.name,
        }

        result = NonMusicAboutArtist.de_json(json_dict, client)

        assert result is not None
        assert result.name == self.name

    def test_equality(self) -> None:
        a = NonMusicAboutArtist(name=self.name)
        b = NonMusicAboutArtist(name=None)
        c = NonMusicAboutArtist(name=self.name)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
