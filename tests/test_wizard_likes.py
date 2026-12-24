from typing import Dict, List, Union

from yandex_music import Client, JSONType, WizardLikes, WizardProgress


class TestWizardLikes:
    liked_artists: List[Union[str, int]] = ['12345', '67890']

    def test_expected_values(self, wizard_likes: WizardLikes, wizard_progress: WizardProgress) -> None:
        assert wizard_likes.liked_artists == self.liked_artists
        assert wizard_likes.progress == wizard_progress

    def test_de_json_none(self, client: Client) -> None:
        assert WizardLikes.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardLikes.de_list([], client) == []

    def test_de_json_all(self, client: Client, wizard_progress: WizardProgress) -> None:
        json_dict: Dict[str, JSONType] = {
            'likedArtists': self.liked_artists,
            'progress': wizard_progress.to_dict(),
        }

        result = WizardLikes.de_json(json_dict, client)

        assert result is not None
        assert result.liked_artists == self.liked_artists
        assert result.progress == wizard_progress

    def test_equality(self, wizard_progress: WizardProgress) -> None:
        a = WizardLikes(liked_artists=self.liked_artists, progress=wizard_progress)
        b = WizardLikes(liked_artists=['other'], progress=wizard_progress)
        c = WizardLikes(liked_artists=self.liked_artists, progress=wizard_progress)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
