from typing import Dict

from yandex_music import Client, JSONType, WheelFeedbackItem


class TestWheelFeedbackItem:
    type = 'fake-type'
    id = 'fake-id'

    def test_expected_values(self, wheel_feedback_item: WheelFeedbackItem) -> None:
        assert wheel_feedback_item.type == self.type
        assert wheel_feedback_item.id == self.id

    def test_de_json_none(self, client: Client) -> None:
        assert WheelFeedbackItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelFeedbackItem.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'id': self.id,
        }

        result = WheelFeedbackItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.id == self.id

    def test_equality(self) -> None:
        a = WheelFeedbackItem(type=self.type, id=self.id)
        b = WheelFeedbackItem(type=None, id=self.id)
        c = WheelFeedbackItem(type=self.type, id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
