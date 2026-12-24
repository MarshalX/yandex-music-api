from typing import Dict

from yandex_music import Client, DynamicPageAction, DynamicPageButton, JSONType


class TestDynamicPageButton:
    text = 'Подробнее'
    text_color = '#111111'
    color = '#222222'

    def test_expected_values(
        self, dynamic_page_button: DynamicPageButton, dynamic_page_action: DynamicPageAction
    ) -> None:
        assert dynamic_page_button.text == self.text
        assert dynamic_page_button.text_color == self.text_color
        assert dynamic_page_button.color == self.color
        assert dynamic_page_button.action == dynamic_page_action

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageButton.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageButton.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'text': self.text}

        result = DynamicPageButton.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text

    def test_de_json_all(self, client: Client, dynamic_page_action: DynamicPageAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'textColor': self.text_color,
            'color': self.color,
            'action': dynamic_page_action.to_dict(),
        }

        result = DynamicPageButton.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.text_color == self.text_color
        assert result.color == self.color
        assert result.action == dynamic_page_action

    def test_equality(self, dynamic_page_action: DynamicPageAction) -> None:
        a = DynamicPageButton(text=self.text, action=dynamic_page_action)
        b = DynamicPageButton(text='other', action=dynamic_page_action)
        c = DynamicPageButton(text=self.text, action=dynamic_page_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
