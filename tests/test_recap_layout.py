from typing import Dict

from yandex_music import Client, JSONType, RecapLayout


class TestRecapLayout:
    type = 'fake-type'

    def test_expected_values(self, recap_layout: RecapLayout) -> None:
        assert recap_layout.type == self.type

    def test_de_json_none(self, client: Client) -> None:
        assert RecapLayout.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapLayout.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
        }

        result = RecapLayout.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type

    def test_equality(self) -> None:
        a = RecapLayout(type=self.type)
        b = RecapLayout(type=None)
        c = RecapLayout(type=self.type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
