from typing import Dict

from yandex_music import Client, JSONType, RecapFontSize, RecapTextStyle


class TestRecapTextStyle:
    font = 'fake-font'
    line_height_multiplier = 22.5
    text_align = 'fake-text-align'
    color = '#a1b2c3'

    def test_expected_values(self, recap_text_style: RecapTextStyle, recap_font_size: RecapFontSize) -> None:
        assert recap_text_style.font == self.font
        assert recap_text_style.font_size == recap_font_size
        assert recap_text_style.line_height_multiplier == self.line_height_multiplier
        assert recap_text_style.text_align == self.text_align
        assert recap_text_style.color == self.color

    def test_de_json_none(self, client: Client) -> None:
        assert RecapTextStyle.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapTextStyle.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_font_size: RecapFontSize) -> None:
        json_dict: Dict[str, JSONType] = {
            'font': self.font,
            'fontSize': recap_font_size.to_dict(),
            'lineHeightMultiplier': self.line_height_multiplier,
            'textAlign': self.text_align,
            'color': self.color,
        }

        result = RecapTextStyle.de_json(json_dict, client)

        assert result is not None
        assert result.font == self.font
        assert result.font_size == recap_font_size
        assert result.line_height_multiplier == self.line_height_multiplier
        assert result.text_align == self.text_align
        assert result.color == self.color

    def test_equality(self, recap_font_size: RecapFontSize) -> None:
        a = RecapTextStyle(font=self.font, font_size=recap_font_size, color=self.color)
        b = RecapTextStyle(font=None, font_size=recap_font_size, color=self.color)
        c = RecapTextStyle(font=self.font, font_size=recap_font_size, color=self.color)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
