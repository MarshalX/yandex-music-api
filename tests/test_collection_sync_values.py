from typing import Dict

from yandex_music import Client, CollectionSyncItem, CollectionSyncValues, JSONType


class TestCollectionSyncValues:
    def test_expected_values(
        self, collection_sync_values: CollectionSyncValues, collection_sync_item: CollectionSyncItem
    ) -> None:
        assert collection_sync_values.liked == [collection_sync_item]
        assert collection_sync_values.disliked == [collection_sync_item]

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncValues.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncValues.de_list([], client) == []

    def test_de_json_all(self, client: Client, collection_sync_item: CollectionSyncItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'liked': [collection_sync_item.to_dict()],
            'disliked': [collection_sync_item.to_dict()],
        }

        result = CollectionSyncValues.de_json(json_dict, client)

        assert result is not None
        assert result.liked == [collection_sync_item]
        assert result.disliked == [collection_sync_item]

    def test_equality(self, collection_sync_item: CollectionSyncItem) -> None:
        a = CollectionSyncValues(liked=[collection_sync_item], disliked=[collection_sync_item])
        b = CollectionSyncValues(liked=[], disliked=[collection_sync_item])
        c = CollectionSyncValues(liked=[collection_sync_item], disliked=[collection_sync_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
