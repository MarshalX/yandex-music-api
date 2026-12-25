from typing import Dict, List, Union

from yandex_music import Client, JSONType, WizardArtist, WizardGenre, WizardProgress, WizardSimilarArtists


class TestWizardSimilarArtists:
    liked_artists: List[Union[str, int]] = ['12345', '67890']
    pumpkin = False

    def test_expected_values(
        self,
        wizard_similar_artists: WizardSimilarArtists,
        wizard_artist: WizardArtist,
        wizard_genre: WizardGenre,
        wizard_progress: WizardProgress,
    ) -> None:
        assert wizard_similar_artists.artists == [wizard_artist]
        assert wizard_similar_artists.liked_artists == self.liked_artists
        assert wizard_similar_artists.progress == wizard_progress
        assert wizard_similar_artists.pumpkin is self.pumpkin
        assert wizard_similar_artists.genres == [wizard_genre]

    def test_de_json_none(self, client: Client) -> None:
        assert WizardSimilarArtists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WizardSimilarArtists.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, wizard_artist: WizardArtist, wizard_genre: WizardGenre, wizard_progress: WizardProgress
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'artists': [wizard_artist.to_dict()],
            'likedArtists': self.liked_artists,
            'progress': wizard_progress.to_dict(),
            'pumpkin': self.pumpkin,
            'genres': [wizard_genre.to_dict()],
        }

        result = WizardSimilarArtists.de_json(json_dict, client)

        assert result is not None
        assert result.artists == [wizard_artist]
        assert result.liked_artists == self.liked_artists
        assert result.progress == wizard_progress
        assert result.pumpkin is self.pumpkin
        assert result.genres == [wizard_genre]

    def test_equality(self, wizard_artist: WizardArtist) -> None:
        a = WizardSimilarArtists(artists=[wizard_artist], liked_artists=self.liked_artists)
        b = WizardSimilarArtists(artists=[wizard_artist], liked_artists=['other'])
        c = WizardSimilarArtists(artists=[wizard_artist], liked_artists=self.liked_artists)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
