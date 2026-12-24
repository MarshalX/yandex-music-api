from typing import Dict

from yandex_music import Client, CollectionSync, CollectionSyncSections, JSONType


class TestCollectionSync:
    def test_expected_values(
        self, collection_sync: CollectionSync, collection_sync_sections: CollectionSyncSections
    ) -> None:
        assert collection_sync.values == collection_sync_sections

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSync.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSync.de_list([], client) == []

    def test_de_json_all(self, client: Client, collection_sync_sections: CollectionSyncSections) -> None:
        json_dict: Dict[str, JSONType] = {
            'values': collection_sync_sections.to_dict(),
        }

        result = CollectionSync.de_json(json_dict, client)

        assert result is not None
        assert result.values == collection_sync_sections

    def test_equality(self, collection_sync_sections: CollectionSyncSections) -> None:
        a = CollectionSync(values=collection_sync_sections)
        b = CollectionSync(values=None)
        c = CollectionSync(values=collection_sync_sections)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
