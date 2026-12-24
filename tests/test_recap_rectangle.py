from typing import Dict

from yandex_music import Client, JSONType, RecapRectangle


class TestRecapRectangle:
    x = 1.5
    y = 1.5
    z = 1.5
    width = 5.5
    height = 6.5

    def test_expected_values(self, recap_rectangle: RecapRectangle) -> None:
        assert recap_rectangle.x == self.x
        assert recap_rectangle.y == self.y
        assert recap_rectangle.z == self.z
        assert recap_rectangle.width == self.width
        assert recap_rectangle.height == self.height

    def test_de_json_none(self, client: Client) -> None:
        assert RecapRectangle.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapRectangle.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'x': self.x,
            'y': self.y,
            'z': self.z,
            'width': self.width,
            'height': self.height,
        }

        result = RecapRectangle.de_json(json_dict, client)

        assert result is not None
        assert result.x == self.x
        assert result.y == self.y
        assert result.z == self.z
        assert result.width == self.width
        assert result.height == self.height

    def test_equality(self) -> None:
        a = RecapRectangle(x=self.x, y=self.y, z=self.z, width=self.width, height=self.height)
        b = RecapRectangle(x=None, y=self.y, z=self.z, width=self.width, height=self.height)
        c = RecapRectangle(x=self.x, y=self.y, z=self.z, width=self.width, height=self.height)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
