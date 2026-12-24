from typing import Dict

from yandex_music import Client, EditorialAlbums, JSONType


class TestEditorialAlbums:
    title = 'Тестовый заголовок'
    type_for_from = 'fake-type-for-from'
    entities = [18]

    def test_expected_values(self, editorial_albums: EditorialAlbums) -> None:
        assert editorial_albums.title == self.title
        assert editorial_albums.type_for_from == self.type_for_from
        assert editorial_albums.entities == self.entities

    def test_de_json_none(self, client: Client) -> None:
        assert EditorialAlbums.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert EditorialAlbums.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'typeForFrom': self.type_for_from,
            'entities': self.entities,
        }

        result = EditorialAlbums.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.type_for_from == self.type_for_from
        assert result.entities == self.entities

    def test_equality(self) -> None:
        a = EditorialAlbums(title=self.title, entities=self.entities)
        b = EditorialAlbums(title=None, entities=self.entities)
        c = EditorialAlbums(title=self.title, entities=self.entities)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
