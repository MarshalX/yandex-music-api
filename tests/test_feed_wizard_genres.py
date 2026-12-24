from typing import Dict

from yandex_music import Client, FeedWizardGenres, JSONType, WizardGenre


class TestFeedWizardGenres:
    def test_expected_values(self, feed_wizard_genres: FeedWizardGenres, wizard_genre: WizardGenre) -> None:
        assert feed_wizard_genres.genres == [wizard_genre]

    def test_de_json_none(self, client: Client) -> None:
        assert FeedWizardGenres.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FeedWizardGenres.de_list([], client) == []

    def test_de_json_all(self, client: Client, wizard_genre: WizardGenre) -> None:
        json_dict: Dict[str, JSONType] = {
            'genres': [wizard_genre.to_dict()],
        }

        result = FeedWizardGenres.de_json(json_dict, client)

        assert result is not None
        assert result.genres == [wizard_genre]

    def test_equality(self, wizard_genre: WizardGenre) -> None:
        a = FeedWizardGenres(genres=[wizard_genre])
        b = FeedWizardGenres(genres=None)
        c = FeedWizardGenres(genres=[wizard_genre])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
