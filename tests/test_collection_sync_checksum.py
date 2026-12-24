from typing import Dict

from yandex_music import Client, CollectionSyncChecksum, JSONType


class TestCollectionSyncChecksum:
    album_ids_mur_mur2 = '101'
    liked_artist_ids_mur_mur2 = '102'
    disliked_artist_ids_mur_mur2 = '103'
    liked_clip_ids_mur_mur2 = '104'
    disliked_clip_ids_mur_mur2 = '105'
    liked_track_ids_mur_mur2 = '106'
    disliked_track_ids_mur_mur2 = '107'
    liked_waves_mur_mur2 = '108'
    track_ids_mur_mur2 = '109'

    def test_expected_values(self, collection_sync_checksum: CollectionSyncChecksum) -> None:
        assert collection_sync_checksum.album_ids_mur_mur2 == self.album_ids_mur_mur2
        assert collection_sync_checksum.liked_artist_ids_mur_mur2 == self.liked_artist_ids_mur_mur2
        assert collection_sync_checksum.disliked_artist_ids_mur_mur2 == self.disliked_artist_ids_mur_mur2
        assert collection_sync_checksum.liked_clip_ids_mur_mur2 == self.liked_clip_ids_mur_mur2
        assert collection_sync_checksum.disliked_clip_ids_mur_mur2 == self.disliked_clip_ids_mur_mur2
        assert collection_sync_checksum.liked_track_ids_mur_mur2 == self.liked_track_ids_mur_mur2
        assert collection_sync_checksum.disliked_track_ids_mur_mur2 == self.disliked_track_ids_mur_mur2
        assert collection_sync_checksum.liked_waves_mur_mur2 == self.liked_waves_mur_mur2
        assert collection_sync_checksum.track_ids_mur_mur2 == self.track_ids_mur_mur2

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncChecksum.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncChecksum.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'albumIdsMurMur2': self.album_ids_mur_mur2,
            'likedArtistIdsMurMur2': self.liked_artist_ids_mur_mur2,
            'dislikedArtistIdsMurMur2': self.disliked_artist_ids_mur_mur2,
            'likedClipIdsMurMur2': self.liked_clip_ids_mur_mur2,
            'dislikedClipIdsMurMur2': self.disliked_clip_ids_mur_mur2,
            'likedTrackIdsMurMur2': self.liked_track_ids_mur_mur2,
            'dislikedTrackIdsMurMur2': self.disliked_track_ids_mur_mur2,
            'likedWavesMurMur2': self.liked_waves_mur_mur2,
            'trackIdsMurMur2': self.track_ids_mur_mur2,
        }

        result = CollectionSyncChecksum.de_json(json_dict, client)

        assert result is not None
        assert result.album_ids_mur_mur2 == self.album_ids_mur_mur2
        assert result.liked_artist_ids_mur_mur2 == self.liked_artist_ids_mur_mur2
        assert result.disliked_artist_ids_mur_mur2 == self.disliked_artist_ids_mur_mur2
        assert result.liked_clip_ids_mur_mur2 == self.liked_clip_ids_mur_mur2
        assert result.disliked_clip_ids_mur_mur2 == self.disliked_clip_ids_mur_mur2
        assert result.liked_track_ids_mur_mur2 == self.liked_track_ids_mur_mur2
        assert result.disliked_track_ids_mur_mur2 == self.disliked_track_ids_mur_mur2
        assert result.liked_waves_mur_mur2 == self.liked_waves_mur_mur2
        assert result.track_ids_mur_mur2 == self.track_ids_mur_mur2

    def test_equality(self) -> None:
        a = CollectionSyncChecksum(
            album_ids_mur_mur2=self.album_ids_mur_mur2,
            liked_artist_ids_mur_mur2=self.liked_artist_ids_mur_mur2,
            disliked_artist_ids_mur_mur2=self.disliked_artist_ids_mur_mur2,
            liked_clip_ids_mur_mur2=self.liked_clip_ids_mur_mur2,
            disliked_clip_ids_mur_mur2=self.disliked_clip_ids_mur_mur2,
            liked_track_ids_mur_mur2=self.liked_track_ids_mur_mur2,
            disliked_track_ids_mur_mur2=self.disliked_track_ids_mur_mur2,
            liked_waves_mur_mur2=self.liked_waves_mur_mur2,
        )
        b = CollectionSyncChecksum(
            album_ids_mur_mur2='other',
            liked_artist_ids_mur_mur2=self.liked_artist_ids_mur_mur2,
            disliked_artist_ids_mur_mur2=self.disliked_artist_ids_mur_mur2,
            liked_clip_ids_mur_mur2=self.liked_clip_ids_mur_mur2,
            disliked_clip_ids_mur_mur2=self.disliked_clip_ids_mur_mur2,
            liked_track_ids_mur_mur2=self.liked_track_ids_mur_mur2,
            disliked_track_ids_mur_mur2=self.disliked_track_ids_mur_mur2,
            liked_waves_mur_mur2=self.liked_waves_mur_mur2,
        )
        c = CollectionSyncChecksum(
            album_ids_mur_mur2=self.album_ids_mur_mur2,
            liked_artist_ids_mur_mur2=self.liked_artist_ids_mur_mur2,
            disliked_artist_ids_mur_mur2=self.disliked_artist_ids_mur_mur2,
            liked_clip_ids_mur_mur2=self.liked_clip_ids_mur_mur2,
            disliked_clip_ids_mur_mur2=self.disliked_clip_ids_mur_mur2,
            liked_track_ids_mur_mur2=self.liked_track_ids_mur_mur2,
            disliked_track_ids_mur_mur2=self.disliked_track_ids_mur_mur2,
            liked_waves_mur_mur2=self.liked_waves_mur_mur2,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
