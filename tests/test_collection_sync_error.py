from typing import Dict

from yandex_music import Client, CollectionSyncError, JSONType


class TestCollectionSyncError:
    code = 'fake-error'

    def test_expected_values(self, collection_sync_error: CollectionSyncError) -> None:
        assert collection_sync_error.code == self.code

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncError.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncError.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'code': self.code,
        }

        result = CollectionSyncError.de_json(json_dict, client)

        assert result is not None
        assert result.code == self.code

    def test_equality(self) -> None:
        a = CollectionSyncError(code=self.code)
        b = CollectionSyncError(code='other')
        c = CollectionSyncError(code=self.code)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
