from typing import Dict

from yandex_music import Client, CollectionSyncPlaylistId, JSONType


class TestCollectionSyncPlaylistId:
    uid = 100500
    kind = 3
    timestamp = '2024-01-01T12:00:00.000Z'

    def test_expected_values(self, collection_sync_playlist_id: CollectionSyncPlaylistId) -> None:
        assert collection_sync_playlist_id.uid == self.uid
        assert collection_sync_playlist_id.kind == self.kind
        assert collection_sync_playlist_id.timestamp == self.timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPlaylistId.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPlaylistId.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'uid': self.uid,
            'kind': self.kind,
            'timestamp': self.timestamp,
        }

        result = CollectionSyncPlaylistId.de_json(json_dict, client)

        assert result is not None
        assert result.uid == self.uid
        assert result.kind == self.kind
        assert result.timestamp == self.timestamp

    def test_equality(self) -> None:
        a = CollectionSyncPlaylistId(uid=self.uid, kind=self.kind, timestamp=self.timestamp)
        b = CollectionSyncPlaylistId(uid=0, kind=self.kind, timestamp=self.timestamp)
        c = CollectionSyncPlaylistId(uid=self.uid, kind=self.kind, timestamp=self.timestamp)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
