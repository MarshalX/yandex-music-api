from typing import Dict

from yandex_music import BookshelfBlock, BookshelfEntity, Client, JSONType


class TestBookshelfBlock:
    id = 'fake-id'
    title = 'Тестовый заголовок'
    type = 'fake-type'
    type_for_from = 'fake-type-for-from'
    view_all_url = 'https://example.com/view_all_url'
    view_all_url_scheme = 'https://example.com/view_all_url_scheme'

    def test_expected_values(self, bookshelf_block: BookshelfBlock, bookshelf_entity: BookshelfEntity) -> None:
        assert bookshelf_block.id == self.id
        assert bookshelf_block.title == self.title
        assert bookshelf_block.type == self.type
        assert bookshelf_block.type_for_from == self.type_for_from
        assert bookshelf_block.view_all_url == self.view_all_url
        assert bookshelf_block.view_all_url_scheme == self.view_all_url_scheme
        assert bookshelf_block.entities == [bookshelf_entity]

    def test_de_json_none(self, client: Client) -> None:
        assert BookshelfBlock.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert BookshelfBlock.de_list([], client) == []

    def test_de_json_all(self, client: Client, bookshelf_entity: BookshelfEntity) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'type': self.type,
            'typeForFrom': self.type_for_from,
            'viewAllUrl': self.view_all_url,
            'viewAllUrlScheme': self.view_all_url_scheme,
            'entities': [bookshelf_entity.to_dict()],
        }

        result = BookshelfBlock.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.type == self.type
        assert result.type_for_from == self.type_for_from
        assert result.view_all_url == self.view_all_url
        assert result.view_all_url_scheme == self.view_all_url_scheme
        assert result.entities == [bookshelf_entity]

    def test_equality(self) -> None:
        a = BookshelfBlock(id=self.id, type=self.type, title=self.title)
        b = BookshelfBlock(id=None, type=self.type, title=self.title)
        c = BookshelfBlock(id=self.id, type=self.type, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
