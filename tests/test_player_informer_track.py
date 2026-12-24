from typing import Dict

from yandex_music import Client, JSONType, PlayerInformerTrack


class TestPlayerInformerTrack:
    track_id = 'fake-track-id'
    artist_ids = ['fake-artist-ids']
    album_id = 'fake-album-id'

    def test_expected_values(self, player_informer_track: PlayerInformerTrack) -> None:
        assert player_informer_track.track_id == self.track_id
        assert player_informer_track.artist_ids == self.artist_ids
        assert player_informer_track.album_id == self.album_id

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerTrack.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerTrack.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackId': self.track_id,
            'artistIds': self.artist_ids,
            'albumId': self.album_id,
        }

        result = PlayerInformerTrack.de_json(json_dict, client)

        assert result is not None
        assert result.track_id == self.track_id
        assert result.artist_ids == self.artist_ids
        assert result.album_id == self.album_id

    def test_equality(self) -> None:
        a = PlayerInformerTrack(track_id=self.track_id, artist_ids=self.artist_ids, album_id=self.album_id)
        b = PlayerInformerTrack(track_id=None, artist_ids=self.artist_ids, album_id=self.album_id)
        c = PlayerInformerTrack(track_id=self.track_id, artist_ids=self.artist_ids, album_id=self.album_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
