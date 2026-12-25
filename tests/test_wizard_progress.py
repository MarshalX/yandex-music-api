from typing import Dict

from yandex_music import Client, JSONType, WizardProgress


class TestWizardProgress:
    text = 'Выберите ещё'
    type = 'test_type'
    min_artists_for_passed_wizard = 5
    count_of_liked_artists = 2
    upper_bound_of_likes = 10
    pass_bound_of_likes = 6
    wizard_finished = False

    def test_expected_values(self, wizard_progress: WizardProgress) -> None:
        assert wizard_progress.text == self.text
        assert wizard_progress.type == self.type
        assert wizard_progress.min_artists_for_passed_wizard == self.min_artists_for_passed_wizard
        assert wizard_progress.count_of_liked_artists == self.count_of_liked_artists
        assert wizard_progress.upper_bound_of_likes == self.upper_bound_of_likes
        assert wizard_progress.pass_bound_of_likes == self.pass_bound_of_likes
        assert wizard_progress.wizard_finished == self.wizard_finished

    def test_de_json_none(self, client: Client) -> None:
        assert WizardProgress.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardProgress.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'type': self.type,
            'minArtistsForPassedWizard': self.min_artists_for_passed_wizard,
            'countOfLikedArtists': self.count_of_liked_artists,
            'upperBoundOfLikes': self.upper_bound_of_likes,
            'passBoundOfLikes': self.pass_bound_of_likes,
            'wizardFinished': self.wizard_finished,
        }

        result = WizardProgress.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.type == self.type
        assert result.min_artists_for_passed_wizard == self.min_artists_for_passed_wizard
        assert result.count_of_liked_artists == self.count_of_liked_artists
        assert result.upper_bound_of_likes == self.upper_bound_of_likes
        assert result.pass_bound_of_likes == self.pass_bound_of_likes
        assert result.wizard_finished == self.wizard_finished

    def test_equality(self) -> None:
        a = WizardProgress(
            type=self.type,
            count_of_liked_artists=self.count_of_liked_artists,
            min_artists_for_passed_wizard=self.min_artists_for_passed_wizard,
        )
        b = WizardProgress(
            type='other',
            count_of_liked_artists=self.count_of_liked_artists,
            min_artists_for_passed_wizard=self.min_artists_for_passed_wizard,
        )
        c = WizardProgress(
            type=self.type,
            count_of_liked_artists=self.count_of_liked_artists,
            min_artists_for_passed_wizard=self.min_artists_for_passed_wizard,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
