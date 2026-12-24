from typing import Dict

from yandex_music import Client, JSONType, SpecialHeaderTheme


class TestSpecialHeaderTheme:
    bg_image_url = 'https://example.com/bg_image_url'
    animation_url = 'https://example.com/animation_url'
    button_color = '#a1b2c3'
    button_title_color = '#a1b2c3'
    text_color = '#a1b2c3'
    title_color = '#a1b2c3'
    doodle_image_url = 'https://example.com/doodle_image_url'

    def test_expected_values(self, special_header_theme: SpecialHeaderTheme) -> None:
        assert special_header_theme.bg_image_url == self.bg_image_url
        assert special_header_theme.animation_url == self.animation_url
        assert special_header_theme.button_color == self.button_color
        assert special_header_theme.button_title_color == self.button_title_color
        assert special_header_theme.text_color == self.text_color
        assert special_header_theme.title_color == self.title_color
        assert special_header_theme.doodle_image_url == self.doodle_image_url

    def test_de_json_none(self, client: Client) -> None:
        assert SpecialHeaderTheme.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SpecialHeaderTheme.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'bgImageUrl': self.bg_image_url,
            'animationUrl': self.animation_url,
            'buttonColor': self.button_color,
            'buttonTitleColor': self.button_title_color,
            'textColor': self.text_color,
            'titleColor': self.title_color,
            'doodleImageUrl': self.doodle_image_url,
        }

        result = SpecialHeaderTheme.de_json(json_dict, client)

        assert result is not None
        assert result.bg_image_url == self.bg_image_url
        assert result.animation_url == self.animation_url
        assert result.button_color == self.button_color
        assert result.button_title_color == self.button_title_color
        assert result.text_color == self.text_color
        assert result.title_color == self.title_color
        assert result.doodle_image_url == self.doodle_image_url

    def test_equality(self) -> None:
        a = SpecialHeaderTheme(bg_image_url=self.bg_image_url, button_color=self.button_color)
        b = SpecialHeaderTheme(bg_image_url=None, button_color=self.button_color)
        c = SpecialHeaderTheme(bg_image_url=self.bg_image_url, button_color=self.button_color)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
