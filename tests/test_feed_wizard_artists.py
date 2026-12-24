from typing import Dict, List, Union

from yandex_music import Artist, Client, FeedWizardArtists, JSONType


class TestFeedWizardArtists:
    liked_artists: List[Union[str, int]] = [23]

    def test_expected_values(self, feed_wizard_artists: FeedWizardArtists, artist: Artist) -> None:
        assert feed_wizard_artists.artists == [artist]
        assert feed_wizard_artists.liked_artists == self.liked_artists

    def test_de_json_none(self, client: Client) -> None:
        assert FeedWizardArtists.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FeedWizardArtists.de_list([], client) == []

    def test_de_json_all(self, client: Client, artist: Artist) -> None:
        json_dict: Dict[str, JSONType] = {
            'artists': [artist.to_dict()],
            'likedArtists': self.liked_artists,
        }

        result = FeedWizardArtists.de_json(json_dict, client)

        assert result is not None
        assert result.artists == [artist]
        assert result.liked_artists == self.liked_artists

    def test_equality(self, artist: Artist) -> None:
        a = FeedWizardArtists(artists=[artist], liked_artists=self.liked_artists)
        b = FeedWizardArtists(artists=None, liked_artists=self.liked_artists)
        c = FeedWizardArtists(artists=[artist], liked_artists=self.liked_artists)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
