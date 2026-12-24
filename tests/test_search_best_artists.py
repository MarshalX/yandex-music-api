from typing import Dict

from yandex_music import Artist, Client, JSONType, SearchBestArtists


class TestSearchBestArtists:
    title = 'Похожие исполнители'

    def test_expected_values(self, search_best_artists: SearchBestArtists, artist: Artist) -> None:
        assert search_best_artists.title == self.title
        assert search_best_artists.artists == [artist]

    def test_de_json_none(self, client: Client) -> None:
        assert SearchBestArtists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchBestArtists.de_list([], client) == []

    def test_de_json_all(self, client: Client, artist: Artist) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'artists': [artist.to_dict()],
        }

        result = SearchBestArtists.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.artists == [artist]

    def test_equality(self, artist: Artist) -> None:
        a = SearchBestArtists(title=self.title, artists=[artist])
        b = SearchBestArtists(title='other', artists=[artist])
        c = SearchBestArtists(title=self.title, artists=[artist])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
