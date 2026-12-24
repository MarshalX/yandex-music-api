from typing import Dict

from yandex_music import Client, CollectionSyncChecksum, CollectionSyncInfo, JSONType


class TestCollectionSyncInfo:
    revision = 15
    snapshot = 7

    def test_expected_values(
        self, collection_sync_info: CollectionSyncInfo, collection_sync_checksum: CollectionSyncChecksum
    ) -> None:
        assert collection_sync_info.revision == self.revision
        assert collection_sync_info.snapshot == self.snapshot
        assert collection_sync_info.checksum == collection_sync_checksum

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncInfo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncInfo.de_list([], client) == []

    def test_de_json_all(self, client: Client, collection_sync_checksum: CollectionSyncChecksum) -> None:
        json_dict: Dict[str, JSONType] = {
            'revision': self.revision,
            'snapshot': self.snapshot,
            'checksum': collection_sync_checksum.to_dict(),
        }

        result = CollectionSyncInfo.de_json(json_dict, client)

        assert result is not None
        assert result.revision == self.revision
        assert result.snapshot == self.snapshot
        assert result.checksum == collection_sync_checksum

    def test_equality(self, collection_sync_checksum: CollectionSyncChecksum) -> None:
        a = CollectionSyncInfo(revision=self.revision, snapshot=self.snapshot, checksum=collection_sync_checksum)
        b = CollectionSyncInfo(revision=0, snapshot=self.snapshot, checksum=collection_sync_checksum)
        c = CollectionSyncInfo(revision=self.revision, snapshot=self.snapshot, checksum=collection_sync_checksum)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
