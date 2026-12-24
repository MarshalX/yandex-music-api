from typing import Dict

from yandex_music import Client, JSONType, WizardCoordinate, WizardSelectedArtist


class TestWizardSelectedArtist:
    id = '12345'

    def test_expected_values(
        self, wizard_selected_artist: WizardSelectedArtist, wizard_coordinate: WizardCoordinate
    ) -> None:
        assert wizard_selected_artist.id == self.id
        assert wizard_selected_artist.coordinate == wizard_coordinate

    def test_de_json_none(self, client: Client) -> None:
        assert WizardSelectedArtist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardSelectedArtist.de_list([], client) == []

    def test_de_json_all(self, client: Client, wizard_coordinate: WizardCoordinate) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'coordinate': wizard_coordinate.to_dict(),
        }

        result = WizardSelectedArtist.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.coordinate == wizard_coordinate

    def test_equality(self, wizard_coordinate: WizardCoordinate) -> None:
        a = WizardSelectedArtist(id=self.id, coordinate=wizard_coordinate)
        b = WizardSelectedArtist(id='other', coordinate=wizard_coordinate)
        c = WizardSelectedArtist(id=self.id, coordinate=wizard_coordinate)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c

    def test_to_dict_for_request(self) -> None:
        artist = WizardSelectedArtist(id=self.id, coordinate=WizardCoordinate(x=1, y=2))

        assert artist.to_dict(for_request=True) == {'id': self.id, 'coordinate': {'x': 1, 'y': 2}}
