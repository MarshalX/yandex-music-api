from typing import Dict

from yandex_music import Client, JSONType, RecapUserAction


class TestRecapUserAction:
    type = 'fake-type'

    def test_expected_values(self, recap_user_action: RecapUserAction) -> None:
        assert recap_user_action.type == self.type

    def test_de_json_none(self, client: Client) -> None:
        assert RecapUserAction.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapUserAction.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
        }

        result = RecapUserAction.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type

    def test_equality(self) -> None:
        a = RecapUserAction(type=self.type)
        b = RecapUserAction(type=None)
        c = RecapUserAction(type=self.type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
