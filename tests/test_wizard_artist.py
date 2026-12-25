from typing import Dict

from yandex_music import Client, Cover, JSONType, WizardArtist, WizardCoordinate, WizardGenre


class TestWizardArtist:
    id = '12345'
    name = 'Тестовый исполнитель'
    has_trailer = False

    def test_expected_values(
        self,
        wizard_artist: WizardArtist,
        cover: Cover,
        wizard_coordinate: WizardCoordinate,
        wizard_genre: WizardGenre,
    ) -> None:
        assert wizard_artist.id == self.id
        assert wizard_artist.name == self.name
        assert wizard_artist.cover == cover
        assert wizard_artist.coordinate == wizard_coordinate
        assert wizard_artist.genres == [wizard_genre]
        assert wizard_artist.has_trailer is self.has_trailer

    def test_de_json_none(self, client: Client) -> None:
        assert WizardArtist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardArtist.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, cover: Cover, wizard_coordinate: WizardCoordinate, wizard_genre: WizardGenre
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'name': self.name,
            'cover': cover.to_dict(),
            'coordinate': wizard_coordinate.to_dict(),
            'genres': [wizard_genre.to_dict()],
            'hasTrailer': self.has_trailer,
        }

        result = WizardArtist.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.name == self.name
        assert result.cover == cover
        assert result.coordinate == wizard_coordinate
        assert result.genres == [wizard_genre]
        assert result.has_trailer is self.has_trailer

    def test_equality(self, wizard_coordinate: WizardCoordinate) -> None:
        a = WizardArtist(id=self.id, coordinate=wizard_coordinate)
        b = WizardArtist(id='other', coordinate=wizard_coordinate)
        c = WizardArtist(id=self.id, coordinate=wizard_coordinate)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
