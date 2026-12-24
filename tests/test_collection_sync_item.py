from typing import Dict

from yandex_music import Client, CollectionSyncItem, JSONType


class TestCollectionSyncItem:
    track_id = '12345'
    album_id = '678'
    artist_id = 41
    clip_id = '55'
    seeds = ['genre:rock']
    timestamp = '2024-01-01T12:00:00.000Z'

    def test_expected_values(self, collection_sync_item: CollectionSyncItem) -> None:
        assert collection_sync_item.track_id == self.track_id
        assert collection_sync_item.album_id == self.album_id
        assert collection_sync_item.artist_id == self.artist_id
        assert collection_sync_item.clip_id == self.clip_id
        assert collection_sync_item.seeds == self.seeds
        assert collection_sync_item.timestamp == self.timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncItem.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackId': self.track_id,
            'albumId': self.album_id,
            'artistId': self.artist_id,
            'clipId': self.clip_id,
            'seeds': self.seeds,
            'timestamp': self.timestamp,
        }

        result = CollectionSyncItem.de_json(json_dict, client)

        assert result is not None
        assert result.track_id == self.track_id
        assert result.album_id == self.album_id
        assert result.artist_id == self.artist_id
        assert result.clip_id == self.clip_id
        assert result.seeds == self.seeds
        assert result.timestamp == self.timestamp

    def test_equality(self) -> None:
        a = CollectionSyncItem(
            track_id=self.track_id,
            album_id=self.album_id,
            artist_id=self.artist_id,
            clip_id=self.clip_id,
            seeds=self.seeds,
            timestamp=self.timestamp,
        )
        b = CollectionSyncItem(
            track_id='other',
            album_id=self.album_id,
            artist_id=self.artist_id,
            clip_id=self.clip_id,
            seeds=self.seeds,
            timestamp=self.timestamp,
        )
        c = CollectionSyncItem(
            track_id=self.track_id,
            album_id=self.album_id,
            artist_id=self.artist_id,
            clip_id=self.clip_id,
            seeds=self.seeds,
            timestamp=self.timestamp,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
