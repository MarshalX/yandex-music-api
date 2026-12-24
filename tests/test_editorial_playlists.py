from typing import Dict

from yandex_music import Client, EditorialPlaylists, JSONType, PlaylistId


class TestEditorialPlaylists:
    title = 'Тестовый заголовок'
    type_for_from = 'fake-type-for-from'

    def test_expected_values(self, editorial_playlists: EditorialPlaylists, playlist_id: PlaylistId) -> None:
        assert editorial_playlists.title == self.title
        assert editorial_playlists.type_for_from == self.type_for_from
        assert editorial_playlists.entities == [playlist_id]

    def test_de_json_none(self, client: Client) -> None:
        assert EditorialPlaylists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert EditorialPlaylists.de_list([], client) == []

    def test_de_json_all(self, client: Client, playlist_id: PlaylistId) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'typeForFrom': self.type_for_from,
            'entities': [playlist_id.to_dict()],
        }

        result = EditorialPlaylists.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.type_for_from == self.type_for_from
        assert result.entities == [playlist_id]

    def test_equality(self, playlist_id: PlaylistId) -> None:
        a = EditorialPlaylists(title=self.title, entities=[playlist_id])
        b = EditorialPlaylists(title=None, entities=[playlist_id])
        c = EditorialPlaylists(title=self.title, entities=[playlist_id])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
