from typing import Dict

from yandex_music import Client, JSONType, WizardCoordinate


class TestWizardCoordinate:
    x = 3
    y = 4

    def test_expected_values(self, wizard_coordinate: WizardCoordinate) -> None:
        assert wizard_coordinate.x == self.x
        assert wizard_coordinate.y == self.y

    def test_de_json_none(self, client: Client) -> None:
        assert WizardCoordinate.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardCoordinate.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'x': self.x,
            'y': self.y,
        }

        result = WizardCoordinate.de_json(json_dict, client)

        assert result is not None
        assert result.x == self.x
        assert result.y == self.y

    def test_equality(self) -> None:
        a = WizardCoordinate(x=self.x, y=self.y)
        b = WizardCoordinate(x=0, y=self.y)
        c = WizardCoordinate(x=self.x, y=self.y)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
