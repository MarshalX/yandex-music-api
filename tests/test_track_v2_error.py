from typing import Dict

from yandex_music import Client, JSONType, TrackV2Error


class TestTrackV2Error:
    id = '12345'
    error = 'not-found'

    def test_expected_values(self, track_v2_error: TrackV2Error) -> None:
        assert track_v2_error.id == self.id
        assert track_v2_error.error == self.error

    def test_de_json_none(self, client: Client) -> None:
        assert TrackV2Error.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackV2Error.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'error': self.error,
        }

        result = TrackV2Error.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.error == self.error

    def test_equality(self) -> None:
        a = TrackV2Error(id=self.id, error=self.error)
        b = TrackV2Error(id='other', error=self.error)
        c = TrackV2Error(id=self.id, error=self.error)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
