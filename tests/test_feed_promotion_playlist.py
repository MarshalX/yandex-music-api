from typing import Dict

from yandex_music import Client, FeedPromotionPlaylist, JSONType, Playlist


class TestFeedPromotionPlaylist:
    def test_expected_values(self, feed_promotion_playlist: FeedPromotionPlaylist, playlist: Playlist) -> None:
        assert feed_promotion_playlist.playlist == playlist

    def test_de_json_none(self, client: Client) -> None:
        assert FeedPromotionPlaylist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert FeedPromotionPlaylist.de_list([], client) == []

    def test_de_json_all(self, client: Client, playlist: Playlist) -> None:
        json_dict: Dict[str, JSONType] = {
            'playlist': playlist.to_dict(),
        }

        result = FeedPromotionPlaylist.de_json(json_dict, client)

        assert result is not None
        assert result.playlist == playlist

    def test_equality(self, playlist: Playlist) -> None:
        a = FeedPromotionPlaylist(playlist=playlist)
        b = FeedPromotionPlaylist(playlist=None)
        c = FeedPromotionPlaylist(playlist=playlist)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
