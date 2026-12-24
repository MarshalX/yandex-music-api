from typing import Dict

from yandex_music import Client, JSONType, SearchBestOverview


class TestSearchBestOverview:
    title = 'О группе'
    message = 'Выдуманная группа из теста.'
    expandable = True
    visible_lines = 3

    def test_expected_values(self, search_best_overview: SearchBestOverview) -> None:
        assert search_best_overview.title == self.title
        assert search_best_overview.message == self.message
        assert search_best_overview.expandable is self.expandable
        assert search_best_overview.visible_lines == self.visible_lines

    def test_de_json_none(self, client: Client) -> None:
        assert SearchBestOverview.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchBestOverview.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'message': self.message,
            'expandable': self.expandable,
            'visibleLines': self.visible_lines,
        }

        result = SearchBestOverview.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.message == self.message
        assert result.expandable is self.expandable
        assert result.visible_lines == self.visible_lines

    def test_equality(self) -> None:
        a = SearchBestOverview(
            title=self.title, message=self.message, expandable=self.expandable, visible_lines=self.visible_lines
        )
        b = SearchBestOverview(
            title='other', message=self.message, expandable=self.expandable, visible_lines=self.visible_lines
        )
        c = SearchBestOverview(
            title=self.title, message=self.message, expandable=self.expandable, visible_lines=self.visible_lines
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
