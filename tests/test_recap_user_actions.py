from typing import Dict

from yandex_music import Client, JSONType, RecapUserAction, RecapUserActions


class TestRecapUserActions:
    def test_expected_values(self, recap_user_actions: RecapUserActions, recap_user_action: RecapUserAction) -> None:
        assert recap_user_actions.forward == recap_user_action
        assert recap_user_actions.backward == recap_user_action

    def test_de_json_none(self, client: Client) -> None:
        assert RecapUserActions.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapUserActions.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_user_action: RecapUserAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'forward': recap_user_action.to_dict(),
            'backward': recap_user_action.to_dict(),
        }

        result = RecapUserActions.de_json(json_dict, client)

        assert result is not None
        assert result.forward == recap_user_action
        assert result.backward == recap_user_action

    def test_equality(self, recap_user_action: RecapUserAction) -> None:
        a = RecapUserActions(forward=recap_user_action, backward=recap_user_action)
        b = RecapUserActions(forward=None, backward=recap_user_action)
        c = RecapUserActions(forward=recap_user_action, backward=recap_user_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
