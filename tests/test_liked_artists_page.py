from typing import Dict

from yandex_music import Client, JSONType, Like, LikedArtistsPage, Pager


class TestLikedArtistsPage:
    def test_expected_values(self, liked_artists_page: LikedArtistsPage, like_artist: Like, pager: Pager) -> None:
        assert liked_artists_page.artists == [like_artist]
        assert liked_artists_page.pager == pager

    def test_de_json_none(self, client: Client) -> None:
        assert LikedArtistsPage.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LikedArtistsPage.de_list([], client) == []

    def test_de_json_all(self, client: Client, like_artist: Like, pager: Pager) -> None:
        json_dict: Dict[str, JSONType] = {
            'artists': [like_artist.to_dict()],
            'pager': pager.to_dict(),
        }

        result = LikedArtistsPage.de_json(json_dict, client)

        assert result is not None
        assert result.artists == [like_artist]
        assert result.pager == pager

    def test_equality(self, like_artist: Like, pager: Pager) -> None:
        a = LikedArtistsPage(artists=[like_artist], pager=pager)
        b = LikedArtistsPage(artists=[], pager=pager)
        c = LikedArtistsPage(artists=[like_artist], pager=pager)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
