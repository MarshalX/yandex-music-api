from typing import Dict

from yandex_music import Client, CollectionSyncPlaylistRevision, JSONType


class TestCollectionSyncPlaylistRevision:
    uid = '100500'
    kind = '3'
    revision = 5
    snapshot = 7
    all_values_required = True

    def test_expected_values(self, collection_sync_playlist_revision: CollectionSyncPlaylistRevision) -> None:
        assert collection_sync_playlist_revision.uid == self.uid
        assert collection_sync_playlist_revision.kind == self.kind
        assert collection_sync_playlist_revision.revision == self.revision
        assert collection_sync_playlist_revision.snapshot == self.snapshot
        assert collection_sync_playlist_revision.all_values_required is self.all_values_required

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPlaylistRevision.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPlaylistRevision.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'uid': self.uid,
            'kind': self.kind,
            'revision': self.revision,
            'snapshot': self.snapshot,
            'allValuesRequired': self.all_values_required,
        }

        result = CollectionSyncPlaylistRevision.de_json(json_dict, client)

        assert result is not None
        assert result.uid == self.uid
        assert result.kind == self.kind
        assert result.revision == self.revision
        assert result.snapshot == self.snapshot
        assert result.all_values_required is self.all_values_required

    def test_equality(self) -> None:
        a = CollectionSyncPlaylistRevision(
            uid=self.uid,
            kind=self.kind,
            revision=self.revision,
            snapshot=self.snapshot,
            all_values_required=self.all_values_required,
        )
        b = CollectionSyncPlaylistRevision(
            uid='other',
            kind=self.kind,
            revision=self.revision,
            snapshot=self.snapshot,
            all_values_required=self.all_values_required,
        )
        c = CollectionSyncPlaylistRevision(
            uid=self.uid,
            kind=self.kind,
            revision=self.revision,
            snapshot=self.snapshot,
            all_values_required=self.all_values_required,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
