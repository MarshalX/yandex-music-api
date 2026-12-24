from typing import Dict

from yandex_music import Client, JSONType, PlaylistSearchTracks


class TestPlaylistSearchTracks:
    playlist_track_ids = ['101', '102']
    suggested_track_ids = ['201', '202']

    def test_expected_values(self, playlist_search_tracks: PlaylistSearchTracks) -> None:
        assert playlist_search_tracks.playlist_track_ids == self.playlist_track_ids
        assert playlist_search_tracks.suggested_track_ids == self.suggested_track_ids

    def test_de_json_none(self, client: Client) -> None:
        assert PlaylistSearchTracks.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlaylistSearchTracks.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'playlistTrackIds': list(self.playlist_track_ids)}

        result = PlaylistSearchTracks.de_json(json_dict, client)

        assert result is not None
        assert result.playlist_track_ids == self.playlist_track_ids

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'playlistTrackIds': list(self.playlist_track_ids),
            'suggestedTrackIds': list(self.suggested_track_ids),
        }

        result = PlaylistSearchTracks.de_json(json_dict, client)

        assert result is not None
        assert result.playlist_track_ids == self.playlist_track_ids
        assert result.suggested_track_ids == self.suggested_track_ids

    def test_equality(self) -> None:
        a = PlaylistSearchTracks(
            playlist_track_ids=self.playlist_track_ids, suggested_track_ids=self.suggested_track_ids
        )
        b = PlaylistSearchTracks(playlist_track_ids=['999'], suggested_track_ids=self.suggested_track_ids)
        c = PlaylistSearchTracks(
            playlist_track_ids=self.playlist_track_ids, suggested_track_ids=self.suggested_track_ids
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
