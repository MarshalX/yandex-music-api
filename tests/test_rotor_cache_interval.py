from typing import Dict

from yandex_music import Client, JSONType, RotorCacheInterval


class TestRotorCacheInterval:
    start = '01:00'
    end = '05:00'
    time_zone = 'Europe/London'

    def test_expected_values(self, rotor_cache_interval: RotorCacheInterval) -> None:
        assert rotor_cache_interval.start == self.start
        assert rotor_cache_interval.end == self.end
        assert rotor_cache_interval.time_zone == self.time_zone

    def test_de_json_none(self, client: Client) -> None:
        assert RotorCacheInterval.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RotorCacheInterval.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'start': self.start,
            'end': self.end,
            'timeZone': self.time_zone,
        }

        result = RotorCacheInterval.de_json(json_dict, client)

        assert result is not None
        assert result.start == self.start
        assert result.end == self.end
        assert result.time_zone == self.time_zone

    def test_equality(self) -> None:
        a = RotorCacheInterval(start=self.start, end=self.end, time_zone=self.time_zone)
        b = RotorCacheInterval(start='other', end=self.end, time_zone=self.time_zone)
        c = RotorCacheInterval(start=self.start, end=self.end, time_zone=self.time_zone)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
