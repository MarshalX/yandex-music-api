from typing import Dict

from yandex_music import Album, AlbumTrailerStatus, Artist, Client, JSONType, SearchBestAlbum


class TestSearchBestAlbum:
    likes_count = 100
    release_date = '2024-01-01T12:00:00.000Z'
    release_year = '2024'

    def test_expected_values(
        self, search_best_album: SearchBestAlbum, album: Album, artist: Artist, album_trailer_status: AlbumTrailerStatus
    ) -> None:
        assert search_best_album.album == album
        assert search_best_album.artists == [artist]
        assert search_best_album.trailer == album_trailer_status
        assert search_best_album.likes_count == self.likes_count
        assert search_best_album.release_date == self.release_date
        assert search_best_album.release_year == self.release_year

    def test_de_json_none(self, client: Client) -> None:
        assert SearchBestAlbum.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchBestAlbum.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, album: Album, artist: Artist, album_trailer_status: AlbumTrailerStatus
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'album': album.to_dict(),
            'artists': [artist.to_dict()],
            'trailer': album_trailer_status.to_dict(),
            'likesCount': self.likes_count,
            'releaseDate': self.release_date,
            'releaseYear': self.release_year,
        }

        result = SearchBestAlbum.de_json(json_dict, client)

        assert result is not None
        assert result.album == album
        assert result.artists == [artist]
        assert result.trailer == album_trailer_status
        assert result.likes_count == self.likes_count
        assert result.release_date == self.release_date
        assert result.release_year == self.release_year

    def test_equality(self, album: Album, artist: Artist, album_trailer_status: AlbumTrailerStatus) -> None:
        a = SearchBestAlbum(
            album=album,
            artists=[artist],
            trailer=album_trailer_status,
            likes_count=self.likes_count,
            release_date=self.release_date,
            release_year=self.release_year,
        )
        b = SearchBestAlbum(
            album=None,
            artists=[artist],
            trailer=album_trailer_status,
            likes_count=self.likes_count,
            release_date=self.release_date,
            release_year=self.release_year,
        )
        c = SearchBestAlbum(
            album=album,
            artists=[artist],
            trailer=album_trailer_status,
            likes_count=self.likes_count,
            release_date=self.release_date,
            release_year=self.release_year,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
