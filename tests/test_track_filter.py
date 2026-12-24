from typing import Dict

from yandex_music import Client, JSONType, TrackFilter


class TestTrackFilter:
    id = 'fake-id'
    name = 'Тестовый текст'
    tracks = ['fake-tracks']

    def test_expected_values(self, track_filter: TrackFilter) -> None:
        assert track_filter.id == self.id
        assert track_filter.name == self.name
        assert track_filter.tracks == self.tracks

    def test_de_json_none(self, client: Client) -> None:
        assert TrackFilter.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackFilter.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'name': self.name,
            'tracks': self.tracks,
        }

        result = TrackFilter.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.name == self.name
        assert result.tracks == self.tracks

    def test_equality(self) -> None:
        a = TrackFilter(id=self.id, name=self.name)
        b = TrackFilter(id=None, name=self.name)
        c = TrackFilter(id=self.id, name=self.name)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
