from typing import Dict

from yandex_music import BookshelfBlock, BookshelfOverview, Client, JSONType


class TestBookshelfOverview:
    title = 'Тестовый заголовок'

    def test_expected_values(self, bookshelf_overview: BookshelfOverview, bookshelf_block: BookshelfBlock) -> None:
        assert bookshelf_overview.title == self.title
        assert bookshelf_overview.blocks == [bookshelf_block]

    def test_de_json_none(self, client: Client) -> None:
        assert BookshelfOverview.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert BookshelfOverview.de_list([], client) == []

    def test_de_json_all(self, client: Client, bookshelf_block: BookshelfBlock) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'blocks': [bookshelf_block.to_dict()],
        }

        result = BookshelfOverview.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.blocks == [bookshelf_block]

    def test_equality(self, bookshelf_block: BookshelfBlock) -> None:
        a = BookshelfOverview(title=self.title, blocks=[bookshelf_block])
        b = BookshelfOverview(title=None, blocks=[bookshelf_block])
        c = BookshelfOverview(title=self.title, blocks=[bookshelf_block])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
