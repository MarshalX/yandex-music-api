from typing import Dict

from yandex_music import Album, Client, ContinueListenItemData, JSONType, Playlist, Track


class TestContinueListenItemData:
    duration_total = 24
    duration_left = 23

    def test_expected_values(
        self, continue_listen_item_data: ContinueListenItemData, album: Album, playlist: Playlist, track: Track
    ) -> None:
        assert continue_listen_item_data.album == album
        assert continue_listen_item_data.playlist == playlist
        assert continue_listen_item_data.track == track
        assert continue_listen_item_data.duration_total == self.duration_total
        assert continue_listen_item_data.duration_left == self.duration_left

    def test_de_json_none(self, client: Client) -> None:
        assert ContinueListenItemData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ContinueListenItemData.de_list([], client) == []

    def test_de_json_all(self, client: Client, album: Album, playlist: Playlist, track: Track) -> None:
        json_dict: Dict[str, JSONType] = {
            'album': album.to_dict(),
            'playlist': playlist.to_dict(),
            'track': track.to_dict(),
            'durationTotal': self.duration_total,
            'durationLeft': self.duration_left,
        }

        result = ContinueListenItemData.de_json(json_dict, client)

        assert result is not None
        assert result.album == album
        assert result.playlist == playlist
        assert result.track == track
        assert result.duration_total == self.duration_total
        assert result.duration_left == self.duration_left

    def test_equality(self, album: Album, playlist: Playlist, track: Track) -> None:
        a = ContinueListenItemData(album=album, playlist=playlist, track=track)
        b = ContinueListenItemData(album=None, playlist=playlist, track=track)
        c = ContinueListenItemData(album=album, playlist=playlist, track=track)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
