from typing import Dict

from yandex_music import Client, CollectionSyncError, CollectionSyncPresaves, CollectionSyncPresavesValues, JSONType


class TestCollectionSyncPresaves:
    def test_expected_values(
        self,
        collection_sync_presaves: CollectionSyncPresaves,
        collection_sync_presaves_values: CollectionSyncPresavesValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        assert collection_sync_presaves.values == collection_sync_presaves_values
        assert collection_sync_presaves.error == collection_sync_error

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPresaves.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPresaves.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        collection_sync_presaves_values: CollectionSyncPresavesValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'values': collection_sync_presaves_values.to_dict(),
            'error': collection_sync_error.to_dict(),
        }

        result = CollectionSyncPresaves.de_json(json_dict, client)

        assert result is not None
        assert result.values == collection_sync_presaves_values
        assert result.error == collection_sync_error

    def test_equality(
        self, collection_sync_presaves_values: CollectionSyncPresavesValues, collection_sync_error: CollectionSyncError
    ) -> None:
        a = CollectionSyncPresaves(values=collection_sync_presaves_values, error=collection_sync_error)
        b = CollectionSyncPresaves(values=None, error=collection_sync_error)
        c = CollectionSyncPresaves(values=collection_sync_presaves_values, error=collection_sync_error)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
