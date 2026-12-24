from typing import Dict

from yandex_music import Client, JSONType, TrackAvailability


class TestTrackAvailability:
    track_id = '12345'
    available = True

    def test_expected_values(self, track_availability: TrackAvailability) -> None:
        assert track_availability.track_id == self.track_id
        assert track_availability.available is self.available

    def test_de_json_none(self, client: Client) -> None:
        assert TrackAvailability.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackAvailability.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'trackId': self.track_id,
            'available': self.available,
        }

        result = TrackAvailability.de_json(json_dict, client)

        assert result is not None
        assert result.track_id == self.track_id
        assert result.available is self.available

    def test_equality(self) -> None:
        a = TrackAvailability(track_id=self.track_id, available=self.available)
        b = TrackAvailability(track_id='other', available=self.available)
        c = TrackAvailability(track_id=self.track_id, available=self.available)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
