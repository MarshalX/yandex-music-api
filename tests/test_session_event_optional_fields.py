from yandex_music import Client, SessionEvent


class TestSessionEventOptionalFields:
    timestamp = '2024-01-01T12:00:00.000Z'

    def test_positional_arguments_order(self, client: Client) -> None:
        event = SessionEvent('skip', self.timestamp, '12345', 3, None, client=client)

        assert event.client is client
        assert (event.from_, event.track_length_seconds) == (None, None)

    def test_request(self) -> None:
        started = SessionEvent('radioStarted', self.timestamp, from_='fake-from')
        finished = SessionEvent('trackFinished', self.timestamp, '12345', 180, track_length_seconds=180.5)

        assert started.to_dict(for_request=True) == {
            'type': 'radioStarted',
            'timestamp': self.timestamp,
            'trackId': None,
            'totalPlayedSeconds': None,
            'playable': None,
            'from': 'fake-from',
        }
        data = finished.to_dict(for_request=True)
        assert isinstance(data, dict)
        assert data['trackLengthSeconds'] == 180.5

    def test_empty_fields_are_not_sent(self) -> None:
        data = SessionEvent('skip', self.timestamp, '12345', 3).to_dict(for_request=True)

        assert isinstance(data, dict)
        assert 'from' not in data
        assert 'trackLengthSeconds' not in data
