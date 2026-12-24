from typing import Dict

from yandex_music import Client, InfiniteFeedEntity, JSONType, Playlist


class TestInfiniteFeedEntity:
    type = 'auto-playlist'
    auto_playlist_type = 'fake-auto-playlist-type'

    def test_expected_values(self, infinite_feed_entity: InfiniteFeedEntity, playlist: Playlist) -> None:
        assert infinite_feed_entity.type == self.type
        assert infinite_feed_entity.auto_playlist_type == self.auto_playlist_type
        assert infinite_feed_entity.data == playlist

    def test_de_json_none(self, client: Client) -> None:
        assert InfiniteFeedEntity.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert InfiniteFeedEntity.de_list([], client) == []

    def test_de_json_all(self, client: Client, playlist: Playlist) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'autoPlaylistType': self.auto_playlist_type,
            'data': playlist.to_dict(),
        }

        result = InfiniteFeedEntity.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.auto_playlist_type == self.auto_playlist_type
        assert result.data == playlist

    def test_equality(self, playlist: Playlist) -> None:
        a = InfiniteFeedEntity(type=self.type, data=playlist)
        b = InfiniteFeedEntity(type=None, data=playlist)
        c = InfiniteFeedEntity(type=self.type, data=playlist)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
