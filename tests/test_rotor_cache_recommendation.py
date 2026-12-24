from typing import Dict

from yandex_music import Client, JSONType, RotorCacheInterval, RotorCacheRecommendation


class TestRotorCacheRecommendation:
    tracks_to_add = ['12345', '67890']
    tracks_to_delete = ['100500']
    next_request_time = 1577923200
    program_data = [1, 2, 3]

    def test_expected_values(
        self, rotor_cache_recommendation: RotorCacheRecommendation, rotor_cache_interval: RotorCacheInterval
    ) -> None:
        assert rotor_cache_recommendation.tracks_to_add == self.tracks_to_add
        assert rotor_cache_recommendation.tracks_to_delete == self.tracks_to_delete
        assert rotor_cache_recommendation.download_intervals == [rotor_cache_interval]
        assert rotor_cache_recommendation.next_request_time == self.next_request_time
        assert rotor_cache_recommendation.program_data == self.program_data

    def test_de_json_none(self, client: Client) -> None:
        assert RotorCacheRecommendation.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RotorCacheRecommendation.de_list([], client) == []

    def test_de_json_all(self, client: Client, rotor_cache_interval: RotorCacheInterval) -> None:
        json_dict: Dict[str, JSONType] = {
            'tracksToAdd': self.tracks_to_add,
            'tracksToDelete': self.tracks_to_delete,
            'downloadIntervals': [rotor_cache_interval.to_dict()],
            'nextRequestTime': self.next_request_time,
            'programData': self.program_data,
        }

        result = RotorCacheRecommendation.de_json(json_dict, client)

        assert result is not None
        assert result.tracks_to_add == self.tracks_to_add
        assert result.tracks_to_delete == self.tracks_to_delete
        assert result.download_intervals == [rotor_cache_interval]
        assert result.next_request_time == self.next_request_time
        assert result.program_data == self.program_data

    def test_equality(self) -> None:
        a = RotorCacheRecommendation(
            tracks_to_add=self.tracks_to_add,
            tracks_to_delete=self.tracks_to_delete,
            next_request_time=self.next_request_time,
        )
        b = RotorCacheRecommendation(
            tracks_to_add=['other'], tracks_to_delete=self.tracks_to_delete, next_request_time=self.next_request_time
        )
        c = RotorCacheRecommendation(
            tracks_to_add=self.tracks_to_add,
            tracks_to_delete=self.tracks_to_delete,
            next_request_time=self.next_request_time,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
