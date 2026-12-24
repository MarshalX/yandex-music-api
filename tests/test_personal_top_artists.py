from typing import Dict

from yandex_music import Client, JSONType, PersonalTopArtist, PersonalTopArtists


class TestPersonalTopArtists:
    def test_expected_values(
        self, personal_top_artists: PersonalTopArtists, personal_top_artist: PersonalTopArtist
    ) -> None:
        assert personal_top_artists.artists == [personal_top_artist]

    def test_de_json_none(self, client: Client) -> None:
        assert PersonalTopArtists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PersonalTopArtists.de_list([], client) == []

    def test_de_json_all(self, client: Client, personal_top_artist: PersonalTopArtist) -> None:
        json_dict: Dict[str, JSONType] = {
            'artists': [personal_top_artist.to_dict()],
        }

        result = PersonalTopArtists.de_json(json_dict, client)

        assert result is not None
        assert result.artists == [personal_top_artist]

    def test_equality(self, personal_top_artist: PersonalTopArtist) -> None:
        a = PersonalTopArtists(artists=[personal_top_artist])
        b = PersonalTopArtists(artists=None)
        c = PersonalTopArtists(artists=[personal_top_artist])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
