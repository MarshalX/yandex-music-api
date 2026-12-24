from typing import Dict

from yandex_music import Client, DynamicPageAction, JSONType


class TestDynamicPageAction:
    id = 'action_1'
    type = 'test_type'
    value = 'https://example.com/action'
    communication_id = 'communication_1'

    def test_expected_values(self, dynamic_page_action: DynamicPageAction) -> None:
        assert dynamic_page_action.id == self.id
        assert dynamic_page_action.type == self.type
        assert dynamic_page_action.value == self.value
        assert dynamic_page_action.communication_id == self.communication_id

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageAction.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageAction.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'id': self.id}

        result = DynamicPageAction.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'value': self.value,
            'communicationId': self.communication_id,
        }

        result = DynamicPageAction.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.value == self.value
        assert result.communication_id == self.communication_id

    def test_equality(self) -> None:
        a = DynamicPageAction(id=self.id, type=self.type, value=self.value)
        b = DynamicPageAction(id='other', type=self.type, value=self.value)
        c = DynamicPageAction(id=self.id, type=self.type, value=self.value)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
