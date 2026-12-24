from typing import Dict

from yandex_music import Client, JSONType, WheelFeedback, WheelFeedbackItem


class TestWheelFeedback:
    wheel_id = 'fake-wheel-id'
    timestamp = 19
    event_type = 'CLICK'
    position = 3

    def test_expected_values(self, wheel_feedback: WheelFeedback, wheel_feedback_item: WheelFeedbackItem) -> None:
        assert wheel_feedback.wheel_id == self.wheel_id
        assert wheel_feedback.timestamp == self.timestamp
        assert wheel_feedback.event_type == self.event_type
        assert wheel_feedback.item == wheel_feedback_item
        assert wheel_feedback.position == self.position

    def test_de_json_none(self, client: Client) -> None:
        assert WheelFeedback.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelFeedback.de_list([], client) == []

    def test_de_json_all(self, client: Client, wheel_feedback_item: WheelFeedbackItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'wheelId': self.wheel_id,
            'timestamp': self.timestamp,
            'eventType': self.event_type,
            'item': wheel_feedback_item.to_dict(),
            'position': self.position,
        }

        result = WheelFeedback.de_json(json_dict, client)

        assert result is not None
        assert result.wheel_id == self.wheel_id
        assert result.timestamp == self.timestamp
        assert result.event_type == self.event_type
        assert result.item == wheel_feedback_item
        assert result.position == self.position

    def test_equality(self) -> None:
        a = WheelFeedback(wheel_id=self.wheel_id, timestamp=self.timestamp, event_type=self.event_type)
        b = WheelFeedback(wheel_id=None, timestamp=self.timestamp, event_type=self.event_type)
        c = WheelFeedback(wheel_id=self.wheel_id, timestamp=self.timestamp, event_type=self.event_type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
