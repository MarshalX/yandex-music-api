from typing import Dict

from yandex_music import ArtistsWithConcerts, ArtistWithConcerts, Client, JSONType


class TestArtistsWithConcerts:
    def test_expected_values(
        self, artists_with_concerts: ArtistsWithConcerts, artist_with_concerts: ArtistWithConcerts
    ) -> None:
        assert artists_with_concerts.items == [artist_with_concerts]

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistsWithConcerts.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistsWithConcerts.de_list([], client) == []

    def test_de_json_required(self, client: Client, artist_with_concerts: ArtistWithConcerts) -> None:
        json_dict: Dict[str, JSONType] = {'items': [artist_with_concerts.to_dict()]}

        result = ArtistsWithConcerts.de_json(json_dict, client)

        assert result is not None
        assert result.items == [artist_with_concerts]

    def test_de_json_all(self, client: Client, artist_with_concerts: ArtistWithConcerts) -> None:
        json_dict: Dict[str, JSONType] = {
            'items': [artist_with_concerts.to_dict()],
        }

        result = ArtistsWithConcerts.de_json(json_dict, client)

        assert result is not None
        assert result.items == [artist_with_concerts]

    def test_equality(self, artist_with_concerts: ArtistWithConcerts) -> None:
        a = ArtistsWithConcerts(items=[artist_with_concerts])
        b = ArtistsWithConcerts(items=None)
        c = ArtistsWithConcerts(items=[artist_with_concerts])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
