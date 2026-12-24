from typing import Dict

from yandex_music import Client, CollectionSyncError, CollectionSyncPlaylists, CollectionSyncPlaylistsValues, JSONType


class TestCollectionSyncPlaylists:
    def test_expected_values(
        self,
        collection_sync_playlists: CollectionSyncPlaylists,
        collection_sync_playlists_values: CollectionSyncPlaylistsValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        assert collection_sync_playlists.values == collection_sync_playlists_values
        assert collection_sync_playlists.error == collection_sync_error

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPlaylists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPlaylists.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        collection_sync_playlists_values: CollectionSyncPlaylistsValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'values': collection_sync_playlists_values.to_dict(),
            'error': collection_sync_error.to_dict(),
        }

        result = CollectionSyncPlaylists.de_json(json_dict, client)

        assert result is not None
        assert result.values == collection_sync_playlists_values
        assert result.error == collection_sync_error

    def test_equality(
        self,
        collection_sync_playlists_values: CollectionSyncPlaylistsValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        a = CollectionSyncPlaylists(values=collection_sync_playlists_values, error=collection_sync_error)
        b = CollectionSyncPlaylists(values=None, error=collection_sync_error)
        c = CollectionSyncPlaylists(values=collection_sync_playlists_values, error=collection_sync_error)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
