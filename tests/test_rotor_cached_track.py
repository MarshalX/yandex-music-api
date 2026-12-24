from typing import Dict

from yandex_music import Client, JSONType, RotorCachedTrack


class TestRotorCachedTrack:
    id = '12345'
    timestamp = 1577836800

    def test_expected_values(self, rotor_cached_track: RotorCachedTrack) -> None:
        assert rotor_cached_track.id == self.id
        assert rotor_cached_track.timestamp == self.timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert RotorCachedTrack.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RotorCachedTrack.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'timestamp': self.timestamp,
        }

        result = RotorCachedTrack.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.timestamp == self.timestamp

    def test_equality(self) -> None:
        a = RotorCachedTrack(id=self.id, timestamp=self.timestamp)
        b = RotorCachedTrack(id='other', timestamp=self.timestamp)
        c = RotorCachedTrack(id=self.id, timestamp=self.timestamp)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c

    def test_to_dict_for_request(self) -> None:
        track = RotorCachedTrack(id=self.id, timestamp=self.timestamp)

        assert track.to_dict(for_request=True) == {'id': self.id, 'timestamp': self.timestamp}
