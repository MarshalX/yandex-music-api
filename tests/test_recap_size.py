from typing import Dict

from yandex_music import Client, JSONType, RecapSize


class TestRecapSize:
    type = 'fake-type'
    width = 5.5
    height = 6.5

    def test_expected_values(self, recap_size: RecapSize) -> None:
        assert recap_size.type == self.type
        assert recap_size.width == self.width
        assert recap_size.height == self.height

    def test_de_json_none(self, client: Client) -> None:
        assert RecapSize.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapSize.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'width': self.width,
            'height': self.height,
        }

        result = RecapSize.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.width == self.width
        assert result.height == self.height

    def test_equality(self) -> None:
        a = RecapSize(type=self.type, width=self.width, height=self.height)
        b = RecapSize(type=None, width=self.width, height=self.height)
        c = RecapSize(type=self.type, width=self.width, height=self.height)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
