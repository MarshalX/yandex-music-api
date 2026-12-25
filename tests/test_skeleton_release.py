from typing import Dict

from yandex_music import Album, AlbumTrailerStatus, Artist, Client, Cover, JSONType, SkeletonRelease


class TestSkeletonRelease:
    release_date = '2020-01-01T00:00:00+03:00'

    def test_expected_values(
        self,
        skeleton_release: SkeletonRelease,
        album: Album,
        artist: Artist,
        cover: Cover,
        album_trailer_status: AlbumTrailerStatus,
    ) -> None:
        assert skeleton_release.album == album
        assert skeleton_release.artists == [artist]
        assert skeleton_release.cover == cover
        assert skeleton_release.release_date == self.release_date
        assert skeleton_release.trailer == album_trailer_status

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonRelease.de_json({}, client) is None

    def test_de_json_all(
        self, client: Client, album: Album, artist: Artist, cover: Cover, album_trailer_status: AlbumTrailerStatus
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'album': album.to_dict(),
            'artists': [artist.to_dict()],
            'cover': cover.to_dict(),
            'releaseDate': self.release_date,
            'trailer': album_trailer_status.to_dict(),
        }

        result = SkeletonRelease.de_json(json_dict, client)

        assert result is not None
        assert result.album == album
        assert result.artists == [artist]
        assert result.cover == cover
        assert result.release_date == self.release_date
        assert result.trailer == album_trailer_status

    def test_equality(self, album: Album) -> None:
        a = SkeletonRelease(album=album, release_date=self.release_date)
        b = SkeletonRelease(album=album, release_date='other')
        c = SkeletonRelease(album=album, release_date=self.release_date)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
