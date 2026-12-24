from typing import Dict

from yandex_music import Bookshelf, BookshelfEntity, Client, JSONType, Pager


class TestBookshelf:
    title = 'Тестовый заголовок'
    type_for_from = 'fake-type-for-from'

    def test_expected_values(self, bookshelf: Bookshelf, bookshelf_entity: BookshelfEntity, pager: Pager) -> None:
        assert bookshelf.title == self.title
        assert bookshelf.type_for_from == self.type_for_from
        assert bookshelf.entities == [bookshelf_entity]
        assert bookshelf.pager == pager

    def test_de_json_none(self, client: Client) -> None:
        assert Bookshelf.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Bookshelf.de_list([], client) == []

    def test_de_json_all(self, client: Client, bookshelf_entity: BookshelfEntity, pager: Pager) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'typeForFrom': self.type_for_from,
            'entities': [bookshelf_entity.to_dict()],
            'pager': pager.to_dict(),
        }

        result = Bookshelf.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.type_for_from == self.type_for_from
        assert result.entities == [bookshelf_entity]
        assert result.pager == pager

    def test_equality(self, bookshelf_entity: BookshelfEntity) -> None:
        a = Bookshelf(title=self.title, entities=[bookshelf_entity])
        b = Bookshelf(title=None, entities=[bookshelf_entity])
        c = Bookshelf(title=self.title, entities=[bookshelf_entity])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
