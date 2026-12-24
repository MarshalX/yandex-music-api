from typing import Dict

from yandex_music import (
    Client,
    CollectionSyncError,
    CollectionSyncInfo,
    CollectionSyncSection,
    CollectionSyncValues,
    JSONType,
)


class TestCollectionSyncSection:
    def test_expected_values(
        self,
        collection_sync_section: CollectionSyncSection,
        collection_sync_info: CollectionSyncInfo,
        collection_sync_values: CollectionSyncValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        assert collection_sync_section.info == collection_sync_info
        assert collection_sync_section.values == collection_sync_values
        assert collection_sync_section.error == collection_sync_error

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncSection.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncSection.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        collection_sync_info: CollectionSyncInfo,
        collection_sync_values: CollectionSyncValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'info': collection_sync_info.to_dict(),
            'values': collection_sync_values.to_dict(),
            'error': collection_sync_error.to_dict(),
        }

        result = CollectionSyncSection.de_json(json_dict, client)

        assert result is not None
        assert result.info == collection_sync_info
        assert result.values == collection_sync_values
        assert result.error == collection_sync_error

    def test_equality(
        self,
        collection_sync_info: CollectionSyncInfo,
        collection_sync_values: CollectionSyncValues,
        collection_sync_error: CollectionSyncError,
    ) -> None:
        a = CollectionSyncSection(info=collection_sync_info, values=collection_sync_values, error=collection_sync_error)
        b = CollectionSyncSection(info=None, values=collection_sync_values, error=collection_sync_error)
        c = CollectionSyncSection(info=collection_sync_info, values=collection_sync_values, error=collection_sync_error)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
