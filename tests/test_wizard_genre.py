from typing import Dict

from yandex_music import Client, JSONType, WizardGenre


class TestWizardGenre:
    id = 'rock'
    title = 'Тестовый жанр'

    def test_expected_values(self, wizard_genre: WizardGenre) -> None:
        assert wizard_genre.id == self.id
        assert wizard_genre.title == self.title

    def test_de_json_none(self, client: Client) -> None:
        assert WizardGenre.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardGenre.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
        }

        result = WizardGenre.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title

    def test_equality(self) -> None:
        a = WizardGenre(id=self.id)
        b = WizardGenre(id='other')
        c = WizardGenre(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
