from typing import Dict

from yandex_music import Client, CollectionSyncPlaylist, CollectionSyncPlaylistsValues, JSONType


class TestCollectionSyncPlaylistsValues:
    def test_expected_values(
        self,
        collection_sync_playlists_values: CollectionSyncPlaylistsValues,
        collection_sync_playlist: CollectionSyncPlaylist,
    ) -> None:
        assert collection_sync_playlists_values.liked == [collection_sync_playlist]
        assert collection_sync_playlists_values.playlists == [collection_sync_playlist]

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPlaylistsValues.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPlaylistsValues.de_list([], client) == []

    def test_de_json_all(self, client: Client, collection_sync_playlist: CollectionSyncPlaylist) -> None:
        json_dict: Dict[str, JSONType] = {
            'liked': [collection_sync_playlist.to_dict()],
            'playlists': [collection_sync_playlist.to_dict()],
        }

        result = CollectionSyncPlaylistsValues.de_json(json_dict, client)

        assert result is not None
        assert result.liked == [collection_sync_playlist]
        assert result.playlists == [collection_sync_playlist]

    def test_equality(self, collection_sync_playlist: CollectionSyncPlaylist) -> None:
        a = CollectionSyncPlaylistsValues(liked=[collection_sync_playlist], playlists=[collection_sync_playlist])
        b = CollectionSyncPlaylistsValues(liked=[], playlists=[collection_sync_playlist])
        c = CollectionSyncPlaylistsValues(liked=[collection_sync_playlist], playlists=[collection_sync_playlist])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
