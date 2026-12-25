from typing import Dict

from yandex_music import Client, JSONType, LandingItemStyle


class TestLandingItemStyle:
    images_layout_type = 'fake_layout'
    background_color = '#112233'
    title_color = '#FFEEDD'

    def test_expected_values(self, landing_item_style: LandingItemStyle) -> None:
        assert landing_item_style.images_layout_type == self.images_layout_type
        assert landing_item_style.background_color == self.background_color
        assert landing_item_style.title_color == self.title_color

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItemStyle.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'imagesLayoutType': self.images_layout_type,
            'backgroundColor': self.background_color,
            'titleColor': self.title_color,
        }

        result = LandingItemStyle.de_json(json_dict, client)

        assert result is not None
        assert result.images_layout_type == self.images_layout_type
        assert result.background_color == self.background_color
        assert result.title_color == self.title_color

    def test_equality(self) -> None:
        a = LandingItemStyle(
            images_layout_type=self.images_layout_type,
            background_color=self.background_color,
            title_color=self.title_color,
        )
        b = LandingItemStyle(
            images_layout_type='other', background_color=self.background_color, title_color=self.title_color
        )
        c = LandingItemStyle(
            images_layout_type=self.images_layout_type,
            background_color=self.background_color,
            title_color=self.title_color,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
