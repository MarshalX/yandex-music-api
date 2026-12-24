from typing import Dict

from yandex_music import Album, ArtistFamiliarCollection, Client, JSONType, Track


class TestArtistFamiliarCollection:
    track_count = 5
    album_count = 2

    def test_expected_values(
        self, artist_familiar_collection: ArtistFamiliarCollection, track: Track, album: Album
    ) -> None:
        assert artist_familiar_collection.track_count == self.track_count
        assert artist_familiar_collection.album_count == self.album_count
        assert artist_familiar_collection.tracks == [track]
        assert artist_familiar_collection.albums == [album]

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistFamiliarCollection.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ArtistFamiliarCollection.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'trackCount': self.track_count}

        result = ArtistFamiliarCollection.de_json(json_dict, client)

        assert result is not None
        assert result.track_count == self.track_count

    def test_de_json_all(self, client: Client, track: Track, album: Album) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackCount': self.track_count,
            'albumCount': self.album_count,
            'tracks': [track.to_dict()],
            'albums': [album.to_dict()],
        }

        result = ArtistFamiliarCollection.de_json(json_dict, client)

        assert result is not None
        assert result.track_count == self.track_count
        assert result.album_count == self.album_count
        assert result.tracks == [track]
        assert result.albums == [album]

    def test_equality(self, track: Track, album: Album) -> None:
        a = ArtistFamiliarCollection(
            track_count=self.track_count, album_count=self.album_count, tracks=[track], albums=[album]
        )
        b = ArtistFamiliarCollection(track_count=999, album_count=self.album_count, tracks=[track], albums=[album])
        c = ArtistFamiliarCollection(
            track_count=self.track_count, album_count=self.album_count, tracks=[track], albums=[album]
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
