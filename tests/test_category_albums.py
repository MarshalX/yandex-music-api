from typing import Dict

from yandex_music import CategoryAlbums, Client, JSONType


class TestCategoryAlbums:
    title = 'Тестовый заголовок'
    type_for_from = 'fake-type-for-from'
    albums = [16]

    def test_expected_values(self, category_albums: CategoryAlbums) -> None:
        assert category_albums.title == self.title
        assert category_albums.type_for_from == self.type_for_from
        assert category_albums.albums == self.albums

    def test_de_json_none(self, client: Client) -> None:
        assert CategoryAlbums.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CategoryAlbums.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'typeForFrom': self.type_for_from,
            'albums': self.albums,
        }

        result = CategoryAlbums.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.type_for_from == self.type_for_from
        assert result.albums == self.albums

    def test_equality(self) -> None:
        a = CategoryAlbums(title=self.title, albums=self.albums)
        b = CategoryAlbums(title=None, albums=self.albums)
        c = CategoryAlbums(title=self.title, albums=self.albums)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
