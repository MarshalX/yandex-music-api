from typing import Dict

from yandex_music import Client, JSONType, LandingItem, LandingItemData


class TestLandingItem:
    type = 'playlist_item'

    def test_expected_values(self, landing_item: LandingItem, landing_item_data: LandingItemData) -> None:
        assert landing_item.type == self.type
        assert landing_item.data == landing_item_data

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LandingItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, landing_item_data: LandingItemData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': landing_item_data.to_dict(),
        }

        result = LandingItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == landing_item_data

    def test_equality(self, landing_item_data: LandingItemData) -> None:
        a = LandingItem(type=self.type, data=landing_item_data)
        b = LandingItem(type=None, data=landing_item_data)
        c = LandingItem(type=self.type, data=landing_item_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
