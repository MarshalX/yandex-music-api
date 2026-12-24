from typing import Dict

from yandex_music import (
    Client,
    CollectionSyncInfo,
    CollectionSyncItem,
    CollectionSyncPlaylist,
    CollectionSyncPlaylistId,
    JSONType,
)


class TestCollectionSyncPlaylist:
    def test_expected_values(
        self,
        collection_sync_playlist: CollectionSyncPlaylist,
        collection_sync_playlist_id: CollectionSyncPlaylistId,
        collection_sync_info: CollectionSyncInfo,
        collection_sync_item: CollectionSyncItem,
    ) -> None:
        assert collection_sync_playlist.composite_data == collection_sync_playlist_id
        assert collection_sync_playlist.info == collection_sync_info
        assert collection_sync_playlist.values == [collection_sync_item]

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPlaylist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPlaylist.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        collection_sync_playlist_id: CollectionSyncPlaylistId,
        collection_sync_info: CollectionSyncInfo,
        collection_sync_item: CollectionSyncItem,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'compositeData': collection_sync_playlist_id.to_dict(),
            'info': collection_sync_info.to_dict(),
            'values': [collection_sync_item.to_dict()],
        }

        result = CollectionSyncPlaylist.de_json(json_dict, client)

        assert result is not None
        assert result.composite_data == collection_sync_playlist_id
        assert result.info == collection_sync_info
        assert result.values == [collection_sync_item]

    def test_equality(
        self,
        collection_sync_playlist_id: CollectionSyncPlaylistId,
        collection_sync_info: CollectionSyncInfo,
        collection_sync_item: CollectionSyncItem,
    ) -> None:
        a = CollectionSyncPlaylist(
            composite_data=collection_sync_playlist_id, info=collection_sync_info, values=[collection_sync_item]
        )
        b = CollectionSyncPlaylist(composite_data=None, info=collection_sync_info, values=[collection_sync_item])
        c = CollectionSyncPlaylist(
            composite_data=collection_sync_playlist_id, info=collection_sync_info, values=[collection_sync_item]
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
