from typing import Dict

from yandex_music import Client, JSONType, TrackStream


class TestTrackStream:
    track_id = '12345'
    position_sec = 42.5
    track_length_sec = 180.0
    finished = False
    timestamp = '2024-01-01T12:00:00.000Z'

    def test_expected_values(self, track_stream: TrackStream) -> None:
        assert track_stream.track_id == self.track_id
        assert track_stream.position_sec == self.position_sec
        assert track_stream.track_length_sec == self.track_length_sec
        assert track_stream.finished is self.finished
        assert track_stream.timestamp == self.timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert TrackStream.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackStream.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackId': self.track_id,
            'positionSec': self.position_sec,
            'trackLengthSec': self.track_length_sec,
            'finished': self.finished,
            'timestamp': self.timestamp,
        }

        result = TrackStream.de_json(json_dict, client)

        assert result is not None
        assert result.track_id == self.track_id
        assert result.position_sec == self.position_sec
        assert result.track_length_sec == self.track_length_sec
        assert result.finished is self.finished
        assert result.timestamp == self.timestamp

    def test_equality(self) -> None:
        a = TrackStream(
            track_id=self.track_id,
            position_sec=self.position_sec,
            track_length_sec=self.track_length_sec,
            finished=self.finished,
            timestamp=self.timestamp,
        )
        b = TrackStream(
            track_id='other',
            position_sec=self.position_sec,
            track_length_sec=self.track_length_sec,
            finished=self.finished,
            timestamp=self.timestamp,
        )
        c = TrackStream(
            track_id=self.track_id,
            position_sec=self.position_sec,
            track_length_sec=self.track_length_sec,
            finished=self.finished,
            timestamp=self.timestamp,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
