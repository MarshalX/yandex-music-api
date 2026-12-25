from typing import Dict

from yandex_music import Client, JSONType, SkeletonSpecialTheme


class TestSkeletonSpecialTheme:
    bg_image_url = 'example.com/background/%%'
    image_url = 'example.com/image/%%'
    text_color = '#112233'
    button_color = '#223344'
    button_text_color = '#334455'

    def test_expected_values(self, skeleton_special_theme: SkeletonSpecialTheme) -> None:
        assert skeleton_special_theme.bg_image_url == self.bg_image_url
        assert skeleton_special_theme.image_url == self.image_url
        assert skeleton_special_theme.text_color == self.text_color
        assert skeleton_special_theme.button_color == self.button_color
        assert skeleton_special_theme.button_text_color == self.button_text_color

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonSpecialTheme.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'bgImageUrl': self.bg_image_url,
            'imageUrl': self.image_url,
            'textColor': self.text_color,
            'buttonColor': self.button_color,
            'buttonTextColor': self.button_text_color,
        }

        result = SkeletonSpecialTheme.de_json(json_dict, client)

        assert result is not None
        assert result.bg_image_url == self.bg_image_url
        assert result.image_url == self.image_url
        assert result.text_color == self.text_color
        assert result.button_color == self.button_color
        assert result.button_text_color == self.button_text_color

    def test_equality(self) -> None:
        a = SkeletonSpecialTheme(
            bg_image_url=self.bg_image_url,
            image_url=self.image_url,
            text_color=self.text_color,
            button_color=self.button_color,
            button_text_color=self.button_text_color,
        )
        b = SkeletonSpecialTheme(
            bg_image_url='other',
            image_url=self.image_url,
            text_color=self.text_color,
            button_color=self.button_color,
            button_text_color=self.button_text_color,
        )
        c = SkeletonSpecialTheme(
            bg_image_url=self.bg_image_url,
            image_url=self.image_url,
            text_color=self.text_color,
            button_color=self.button_color,
            button_text_color=self.button_text_color,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
