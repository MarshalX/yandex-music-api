from typing import Dict

from yandex_music import Client, JSONType, SearchFilter


class TestSearchFilter:
    id = 'album'
    display_name = 'Альбомы'

    def test_expected_values(self, search_filter: SearchFilter) -> None:
        assert search_filter.id == self.id
        assert search_filter.display_name == self.display_name

    def test_de_json_none(self, client: Client) -> None:
        assert SearchFilter.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchFilter.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'displayName': self.display_name,
        }

        result = SearchFilter.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.display_name == self.display_name

    def test_equality(self) -> None:
        a = SearchFilter(id=self.id, display_name=self.display_name)
        b = SearchFilter(id='other', display_name=self.display_name)
        c = SearchFilter(id=self.id, display_name=self.display_name)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
