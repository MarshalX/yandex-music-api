from typing import Dict

from yandex_music import Client, JSONType, MainPageLabel


class TestMainPageLabel:
    text = 'Тестовая подпись'
    color = '#111111'

    def test_expected_values(self, main_page_label: MainPageLabel) -> None:
        assert main_page_label.text == self.text
        assert main_page_label.color == self.color

    def test_de_json_none(self, client: Client) -> None:
        assert MainPageLabel.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert MainPageLabel.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'text': self.text}

        result = MainPageLabel.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'color': self.color,
        }

        result = MainPageLabel.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.color == self.color

    def test_equality(self) -> None:
        a = MainPageLabel(text=self.text)
        b = MainPageLabel(text='other')
        c = MainPageLabel(text=self.text)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
