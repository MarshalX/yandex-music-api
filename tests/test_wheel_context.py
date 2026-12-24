from typing import Dict

from yandex_music import Client, JSONType, WheelContext, WheelContextData


class TestWheelContext:
    type = 'ALBUM'

    def test_expected_values(self, wheel_context: WheelContext, wheel_context_data: WheelContextData) -> None:
        assert wheel_context.type == self.type
        assert wheel_context.data == wheel_context_data

    def test_de_json_none(self, client: Client) -> None:
        assert WheelContext.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelContext.de_list([], client) == []

    def test_de_json_all(self, client: Client, wheel_context_data: WheelContextData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': wheel_context_data.to_dict(),
        }

        result = WheelContext.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == wheel_context_data

    def test_equality(self, wheel_context_data: WheelContextData) -> None:
        a = WheelContext(type=self.type, data=wheel_context_data)
        b = WheelContext(type=None, data=wheel_context_data)
        c = WheelContext(type=self.type, data=wheel_context_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
