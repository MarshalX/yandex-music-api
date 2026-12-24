from typing import Dict

from yandex_music import Client, JSONType, TracksV2, TrackV2, TrackV2Error


class TestTracksV2:
    def test_expected_values(self, tracks_v2: TracksV2, track_v2: TrackV2, track_v2_error: TrackV2Error) -> None:
        assert tracks_v2.tracks == [track_v2]
        assert tracks_v2.errors == [track_v2_error]

    def test_de_json_none(self, client: Client) -> None:
        assert TracksV2.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TracksV2.de_list([], client) == []

    def test_de_json_all(self, client: Client, track_v2: TrackV2, track_v2_error: TrackV2Error) -> None:
        json_dict: Dict[str, JSONType] = {
            'tracks': [track_v2.to_dict()],
            'errors': [track_v2_error.to_dict()],
        }

        result = TracksV2.de_json(json_dict, client)

        assert result is not None
        assert result.tracks == [track_v2]
        assert result.errors == [track_v2_error]

    def test_equality(self, track_v2: TrackV2, track_v2_error: TrackV2Error) -> None:
        a = TracksV2(tracks=[track_v2], errors=[track_v2_error])
        b = TracksV2(tracks=[], errors=[track_v2_error])
        c = TracksV2(tracks=[track_v2], errors=[track_v2_error])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
