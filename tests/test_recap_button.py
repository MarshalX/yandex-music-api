from typing import Dict

from yandex_music import Client, JSONType, RecapButton, RecapButtonData


class TestRecapButton:
    type = 'SHARE'

    def test_expected_values(self, recap_button: RecapButton, recap_button_data: RecapButtonData) -> None:
        assert recap_button.type == self.type
        assert recap_button.data == recap_button_data

    def test_de_json_none(self, client: Client) -> None:
        assert RecapButton.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapButton.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_button_data: RecapButtonData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': recap_button_data.to_dict(),
        }

        result = RecapButton.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == recap_button_data

    def test_equality(self, recap_button_data: RecapButtonData) -> None:
        a = RecapButton(type=self.type, data=recap_button_data)
        b = RecapButton(type=None, data=recap_button_data)
        c = RecapButton(type=self.type, data=recap_button_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
