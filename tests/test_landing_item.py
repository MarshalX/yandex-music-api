from typing import Dict

from yandex_music import Client, JSONType, LandingItem, LandingItemData, LandingItemStyle


class TestLandingItem:
    type = 'playlist_item'
    title = 'Тестовая станция'
    station_id = 'generative:fake'
    image_url = 'https://example.com/station'
    like_timestamp = '2020-01-01T00:00:00Z'

    def test_expected_values(
        self, landing_item: LandingItem, landing_item_data: LandingItemData, landing_item_style: LandingItemStyle
    ) -> None:
        assert landing_item.type == self.type
        assert landing_item.data == landing_item_data
        assert landing_item.style == landing_item_style
        assert landing_item.title == self.title
        assert landing_item.station_id == self.station_id
        assert landing_item.image_url == self.image_url
        assert landing_item.like_timestamp == self.like_timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LandingItem.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, landing_item_data: LandingItemData, landing_item_style: LandingItemStyle
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': landing_item_data.to_dict(),
            'style': landing_item_style.to_dict(),
            'title': self.title,
            'stationId': self.station_id,
            'imageUrl': self.image_url,
            'likeTimestamp': self.like_timestamp,
        }

        result = LandingItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == landing_item_data
        assert result.style == landing_item_style
        assert result.title == self.title
        assert result.station_id == self.station_id
        assert result.image_url == self.image_url
        assert result.like_timestamp == self.like_timestamp

    def test_equality(self, landing_item_data: LandingItemData) -> None:
        a = LandingItem(type=self.type, data=landing_item_data)
        b = LandingItem(type=None, data=landing_item_data)
        c = LandingItem(type=self.type, data=landing_item_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
