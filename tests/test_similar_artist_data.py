from typing import Dict

from yandex_music import Artist, ArtistTrailerStatus, Client, JSONType, SimilarArtistData


class TestSimilarArtistData:
    def test_expected_values(
        self, similar_artist_data: SimilarArtistData, artist: Artist, artist_trailer_status: ArtistTrailerStatus
    ) -> None:
        assert similar_artist_data.artist == artist
        assert similar_artist_data.trailer == artist_trailer_status

    def test_de_json_none(self, client: Client) -> None:
        assert SimilarArtistData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SimilarArtistData.de_list([], client) == []

    def test_de_json_required(self, client: Client, artist: Artist) -> None:
        json_dict: Dict[str, JSONType] = {'artist': artist.to_dict()}

        result = SimilarArtistData.de_json(json_dict, client)

        assert result is not None
        assert result.artist == artist

    def test_de_json_all(self, client: Client, artist: Artist, artist_trailer_status: ArtistTrailerStatus) -> None:
        json_dict: Dict[str, JSONType] = {
            'artist': artist.to_dict(),
            'trailer': artist_trailer_status.to_dict(),
        }

        result = SimilarArtistData.de_json(json_dict, client)

        assert result is not None
        assert result.artist == artist
        assert result.trailer == artist_trailer_status

    def test_equality(self, artist: Artist) -> None:
        a = SimilarArtistData(artist=artist)
        b = SimilarArtistData(artist=None)
        c = SimilarArtistData(artist=artist)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
