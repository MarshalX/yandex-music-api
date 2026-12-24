from typing import Dict

from yandex_music import Album, Client, JSONType, MetatagArtistEntry, Pager, TopByGenre, Track


class TestTopByGenre:
    genre = 'fake-genre'

    def test_expected_values(
        self,
        top_by_genre: TopByGenre,
        album: Album,
        metatag_artist_entry: MetatagArtistEntry,
        pager: Pager,
        track: Track,
    ) -> None:
        assert top_by_genre.genre == self.genre
        assert top_by_genre.pager == pager
        assert top_by_genre.albums == [album]
        assert top_by_genre.artists == [metatag_artist_entry]
        assert top_by_genre.tracks == [track]

    def test_de_json_none(self, client: Client) -> None:
        assert TopByGenre.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TopByGenre.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, album: Album, metatag_artist_entry: MetatagArtistEntry, pager: Pager, track: Track
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'genre': self.genre,
            'pager': pager.to_dict(),
            'albums': [album.to_dict()],
            'artists': [metatag_artist_entry.to_dict()],
            'tracks': [track.to_dict()],
        }

        result = TopByGenre.de_json(json_dict, client)

        assert result is not None
        assert result.genre == self.genre
        assert result.pager == pager
        assert result.albums == [album]
        assert result.artists == [metatag_artist_entry]
        assert result.tracks == [track]

    def test_equality(self, album: Album, metatag_artist_entry: MetatagArtistEntry, track: Track) -> None:
        a = TopByGenre(genre=self.genre, albums=[album], artists=[metatag_artist_entry], tracks=[track])
        b = TopByGenre(genre=None, albums=[album], artists=[metatag_artist_entry], tracks=[track])
        c = TopByGenre(genre=self.genre, albums=[album], artists=[metatag_artist_entry], tracks=[track])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
