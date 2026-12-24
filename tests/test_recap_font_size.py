from typing import Dict

from yandex_music import Client, JSONType, RecapFontSize


class TestRecapFontSize:
    type = 'FIXED'
    value = 5.5
    min = 3.5
    max = 3.5

    def test_expected_values(self, recap_font_size: RecapFontSize) -> None:
        assert recap_font_size.type == self.type
        assert recap_font_size.value == self.value
        assert recap_font_size.min == self.min
        assert recap_font_size.max == self.max

    def test_de_json_none(self, client: Client) -> None:
        assert RecapFontSize.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapFontSize.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'value': self.value,
            'min': self.min,
            'max': self.max,
        }

        result = RecapFontSize.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.value == self.value
        assert result.min == self.min
        assert result.max == self.max

    def test_equality(self) -> None:
        a = RecapFontSize(type=self.type, value=self.value, min=self.min, max=self.max)
        b = RecapFontSize(type=None, value=self.value, min=self.min, max=self.max)
        c = RecapFontSize(type=self.type, value=self.value, min=self.min, max=self.max)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
