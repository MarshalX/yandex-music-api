from typing import Dict

from yandex_music import Client, JSONType, RecapMargin


class TestRecapMargin:
    left = 4.5
    right = 5.5
    top = 3.5
    bottom = 6.5

    def test_expected_values(self, recap_margin: RecapMargin) -> None:
        assert recap_margin.left == self.left
        assert recap_margin.right == self.right
        assert recap_margin.top == self.top
        assert recap_margin.bottom == self.bottom

    def test_de_json_none(self, client: Client) -> None:
        assert RecapMargin.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapMargin.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'left': self.left,
            'right': self.right,
            'top': self.top,
            'bottom': self.bottom,
        }

        result = RecapMargin.de_json(json_dict, client)

        assert result is not None
        assert result.left == self.left
        assert result.right == self.right
        assert result.top == self.top
        assert result.bottom == self.bottom

    def test_equality(self) -> None:
        a = RecapMargin(left=self.left, right=self.right, top=self.top, bottom=self.bottom)
        b = RecapMargin(left=None, right=self.right, top=self.top, bottom=self.bottom)
        c = RecapMargin(left=self.left, right=self.right, top=self.top, bottom=self.bottom)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
