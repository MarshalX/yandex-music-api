from typing import Dict

from yandex_music import Artist, ChartPosition, Client, JSONType, PersonalTopArtist


class TestPersonalTopArtist:
    listen_time_seconds = 29

    def test_expected_values(
        self, personal_top_artist: PersonalTopArtist, artist: Artist, chart_position: ChartPosition
    ) -> None:
        assert personal_top_artist.artist == artist
        assert personal_top_artist.listen_time_seconds == self.listen_time_seconds
        assert personal_top_artist.top == chart_position

    def test_de_json_none(self, client: Client) -> None:
        assert PersonalTopArtist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PersonalTopArtist.de_list([], client) == []

    def test_de_json_all(self, client: Client, artist: Artist, chart_position: ChartPosition) -> None:
        json_dict: Dict[str, JSONType] = {
            'artist': artist.to_dict(),
            'listenTimeSeconds': self.listen_time_seconds,
            'top': chart_position.to_dict(),
        }

        result = PersonalTopArtist.de_json(json_dict, client)

        assert result is not None
        assert result.artist == artist
        assert result.listen_time_seconds == self.listen_time_seconds
        assert result.top == chart_position

    def test_equality(self, artist: Artist) -> None:
        a = PersonalTopArtist(artist=artist, listen_time_seconds=self.listen_time_seconds)
        b = PersonalTopArtist(artist=None, listen_time_seconds=self.listen_time_seconds)
        c = PersonalTopArtist(artist=artist, listen_time_seconds=self.listen_time_seconds)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
