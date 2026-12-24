from typing import Dict

from yandex_music import Client, JSONType, Wheel, WheelItem


class TestWheel:
    wheel_id = 'fake-wheel-id'

    def test_expected_values(self, wheel: Wheel, wheel_item: WheelItem) -> None:
        assert wheel.wheel_id == self.wheel_id
        assert wheel.items == [wheel_item]

    def test_de_json_none(self, client: Client) -> None:
        assert Wheel.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Wheel.de_list([], client) == []

    def test_de_json_all(self, client: Client, wheel_item: WheelItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'wheelId': self.wheel_id,
            'items': [wheel_item.to_dict()],
        }

        result = Wheel.de_json(json_dict, client)

        assert result is not None
        assert result.wheel_id == self.wheel_id
        assert result.items == [wheel_item]

    def test_equality(self, wheel_item: WheelItem) -> None:
        a = Wheel(wheel_id=self.wheel_id, items=[wheel_item])
        b = Wheel(wheel_id=None, items=[wheel_item])
        c = Wheel(wheel_id=self.wheel_id, items=[wheel_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
