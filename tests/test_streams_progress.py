from typing import Dict

from yandex_music import Client, JSONType, StreamsProgress, TrackStream


class TestStreamsProgress:
    last_sync_timestamp = '2024-01-01T12:00:00.000Z'

    def test_expected_values(self, streams_progress: StreamsProgress, track_stream: TrackStream) -> None:
        assert streams_progress.last_sync_timestamp == self.last_sync_timestamp
        assert streams_progress.track_streams == [track_stream]

    def test_de_json_none(self, client: Client) -> None:
        assert StreamsProgress.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert StreamsProgress.de_list([], client) == []

    def test_de_json_all(self, client: Client, track_stream: TrackStream) -> None:
        json_dict: Dict[str, JSONType] = {
            'lastSyncTimestamp': self.last_sync_timestamp,
            'trackStreams': [track_stream.to_dict()],
        }

        result = StreamsProgress.de_json(json_dict, client)

        assert result is not None
        assert result.last_sync_timestamp == self.last_sync_timestamp
        assert result.track_streams == [track_stream]

    def test_equality(self, track_stream: TrackStream) -> None:
        a = StreamsProgress(last_sync_timestamp=self.last_sync_timestamp, track_streams=[track_stream])
        b = StreamsProgress(last_sync_timestamp='other', track_streams=[track_stream])
        c = StreamsProgress(last_sync_timestamp=self.last_sync_timestamp, track_streams=[track_stream])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
