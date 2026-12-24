from typing import Dict

from yandex_music import Client, JSONType, RecapDisclaimer


class TestRecapDisclaimer:
    text = 'Тестовый текст'
    text_color = '#a1b2c3'

    def test_expected_values(self, recap_disclaimer: RecapDisclaimer) -> None:
        assert recap_disclaimer.text == self.text
        assert recap_disclaimer.text_color == self.text_color

    def test_de_json_none(self, client: Client) -> None:
        assert RecapDisclaimer.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapDisclaimer.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'textColor': self.text_color,
        }

        result = RecapDisclaimer.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.text_color == self.text_color

    def test_equality(self) -> None:
        a = RecapDisclaimer(text=self.text, text_color=self.text_color)
        b = RecapDisclaimer(text=None, text_color=self.text_color)
        c = RecapDisclaimer(text=self.text, text_color=self.text_color)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
