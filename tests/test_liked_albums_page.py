from typing import Dict

from yandex_music import Client, JSONType, Like, LikedAlbumsPage, Pager


class TestLikedAlbumsPage:
    def test_expected_values(self, liked_albums_page: LikedAlbumsPage, like_album: Like, pager: Pager) -> None:
        assert liked_albums_page.albums == [like_album]
        assert liked_albums_page.pager == pager

    def test_de_json_none(self, client: Client) -> None:
        assert LikedAlbumsPage.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LikedAlbumsPage.de_list([], client) == []

    def test_de_json_all(self, client: Client, like_album: Like, pager: Pager) -> None:
        json_dict: Dict[str, JSONType] = {
            'albums': [like_album.to_dict()],
            'pager': pager.to_dict(),
        }

        result = LikedAlbumsPage.de_json(json_dict, client)

        assert result is not None
        assert result.albums == [like_album]
        assert result.pager == pager

    def test_equality(self, like_album: Like, pager: Pager) -> None:
        a = LikedAlbumsPage(albums=[like_album], pager=pager)
        b = LikedAlbumsPage(albums=[], pager=pager)
        c = LikedAlbumsPage(albums=[like_album], pager=pager)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
