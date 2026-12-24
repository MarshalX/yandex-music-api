from typing import Dict

from yandex_music import Client, JSONType, TrackFilter, TrackFilters


class TestTrackFilters:
    def test_expected_values(self, track_filters: TrackFilters, track_filter: TrackFilter) -> None:
        assert track_filters.filters == [track_filter]

    def test_de_json_none(self, client: Client) -> None:
        assert TrackFilters.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackFilters.de_list([], client) == []

    def test_de_json_all(self, client: Client, track_filter: TrackFilter) -> None:
        json_dict: Dict[str, JSONType] = {
            'filters': [track_filter.to_dict()],
        }

        result = TrackFilters.de_json(json_dict, client)

        assert result is not None
        assert result.filters == [track_filter]

    def test_equality(self, track_filter: TrackFilter) -> None:
        a = TrackFilters(filters=[track_filter])
        b = TrackFilters(filters=None)
        c = TrackFilters(filters=[track_filter])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
