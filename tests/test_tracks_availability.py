from typing import Dict

from yandex_music import Client, JSONType, TrackAvailability, TracksAvailability


class TestTracksAvailability:
    def test_expected_values(
        self, tracks_availability: TracksAvailability, track_availability: TrackAvailability
    ) -> None:
        assert tracks_availability.availabilities == [track_availability]

    def test_de_json_none(self, client: Client) -> None:
        assert TracksAvailability.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TracksAvailability.de_list([], client) == []

    def test_de_json_all(self, client: Client, track_availability: TrackAvailability) -> None:
        json_dict: Dict[str, JSONType] = {
            'availabilities': [track_availability.to_dict()],
        }

        result = TracksAvailability.de_json(json_dict, client)

        assert result is not None
        assert result.availabilities == [track_availability]

    def test_equality(self, track_availability: TrackAvailability) -> None:
        a = TracksAvailability(availabilities=[track_availability])
        b = TracksAvailability(availabilities=[])
        c = TracksAvailability(availabilities=[track_availability])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
