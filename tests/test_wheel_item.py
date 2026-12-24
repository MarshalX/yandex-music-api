from typing import Dict

from yandex_music import Client, JSONType, WheelItem, WheelItemData


class TestWheelItem:
    id = 'fake-id'
    type = 'ALBUM'
    style = 'DEFAULT'
    description = 'Тестовое описание'

    def test_expected_values(self, wheel_item: WheelItem, wheel_item_data: WheelItemData) -> None:
        assert wheel_item.id == self.id
        assert wheel_item.type == self.type
        assert wheel_item.style == self.style
        assert wheel_item.description == self.description
        assert wheel_item.data == wheel_item_data

    def test_de_json_none(self, client: Client) -> None:
        assert WheelItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WheelItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, wheel_item_data: WheelItemData) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'style': self.style,
            'description': self.description,
            'data': wheel_item_data.to_dict(),
        }

        result = WheelItem.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.style == self.style
        assert result.description == self.description
        assert result.data == wheel_item_data

    def test_equality(self) -> None:
        a = WheelItem(id=self.id, type=self.type)
        b = WheelItem(id=None, type=self.type)
        c = WheelItem(id=self.id, type=self.type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
