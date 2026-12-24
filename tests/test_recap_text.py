from typing import Dict

from yandex_music import Client, JSONType, RecapText


class TestRecapText:
    title = 'Тестовый заголовок'
    subtitle = 'Тестовый подзаголовок'
    size = 'fake-size'

    def test_expected_values(self, recap_text: RecapText) -> None:
        assert recap_text.title == self.title
        assert recap_text.subtitle == self.subtitle
        assert recap_text.size == self.size

    def test_de_json_none(self, client: Client) -> None:
        assert RecapText.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapText.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'subtitle': self.subtitle,
            'size': self.size,
        }

        result = RecapText.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.size == self.size

    def test_equality(self) -> None:
        a = RecapText(title=self.title, subtitle=self.subtitle)
        b = RecapText(title=None, subtitle=self.subtitle)
        c = RecapText(title=self.title, subtitle=self.subtitle)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
