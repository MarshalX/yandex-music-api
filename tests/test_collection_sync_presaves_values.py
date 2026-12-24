from typing import Dict

from yandex_music import Client, CollectionSyncPresavesValues, JSONType, UpcomingAlbum


class TestCollectionSyncPresavesValues:
    def test_expected_values(
        self, collection_sync_presaves_values: CollectionSyncPresavesValues, upcoming_album: UpcomingAlbum
    ) -> None:
        assert collection_sync_presaves_values.presaved_albums == [upcoming_album]

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionSyncPresavesValues.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionSyncPresavesValues.de_list([], client) == []

    def test_de_json_all(self, client: Client, upcoming_album: UpcomingAlbum) -> None:
        json_dict: Dict[str, JSONType] = {
            'presavedAlbums': [upcoming_album.to_dict()],
        }

        result = CollectionSyncPresavesValues.de_json(json_dict, client)

        assert result is not None
        assert result.presaved_albums == [upcoming_album]

    def test_equality(self, upcoming_album: UpcomingAlbum) -> None:
        a = CollectionSyncPresavesValues(presaved_albums=[upcoming_album])
        b = CollectionSyncPresavesValues(presaved_albums=[])
        c = CollectionSyncPresavesValues(presaved_albums=[upcoming_album])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
