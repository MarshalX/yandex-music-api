from typing import Dict, List, Union

from yandex_music import Client, JSONType, WizardArtist, WizardGenre, WizardInitialArtists, WizardProgress


class TestWizardInitialArtists:
    liked_artists: List[Union[str, int]] = ['12345', '67890']
    pumpkin = False

    def test_expected_values(
        self,
        wizard_initial_artists: WizardInitialArtists,
        wizard_artist: WizardArtist,
        wizard_genre: WizardGenre,
        wizard_progress: WizardProgress,
    ) -> None:
        assert wizard_initial_artists.artists == [wizard_artist]
        assert wizard_initial_artists.genres == [wizard_genre]
        assert wizard_initial_artists.liked_artists == self.liked_artists
        assert wizard_initial_artists.progress == wizard_progress
        assert wizard_initial_artists.pumpkin is self.pumpkin

    def test_de_json_none(self, client: Client) -> None:
        assert WizardInitialArtists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardInitialArtists.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, wizard_artist: WizardArtist, wizard_genre: WizardGenre, wizard_progress: WizardProgress
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'artists': [wizard_artist.to_dict()],
            'genres': [wizard_genre.to_dict()],
            'likedArtists': self.liked_artists,
            'progress': wizard_progress.to_dict(),
            'pumpkin': self.pumpkin,
        }

        result = WizardInitialArtists.de_json(json_dict, client)

        assert result is not None
        assert result.artists == [wizard_artist]
        assert result.genres == [wizard_genre]
        assert result.liked_artists == self.liked_artists
        assert result.progress == wizard_progress
        assert result.pumpkin is self.pumpkin

    def test_equality(self, wizard_artist: WizardArtist, wizard_genre: WizardGenre) -> None:
        a = WizardInitialArtists(artists=[wizard_artist], genres=[wizard_genre], liked_artists=self.liked_artists)
        b = WizardInitialArtists(artists=[wizard_artist], genres=[wizard_genre], liked_artists=['other'])
        c = WizardInitialArtists(artists=[wizard_artist], genres=[wizard_genre], liked_artists=self.liked_artists)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
