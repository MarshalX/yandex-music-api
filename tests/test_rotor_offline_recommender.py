from typing import Dict

from yandex_music import Client, JSONType, RotorOfflineRecommender


class TestRotorOfflineRecommender:
    offline_recommender_source = [1, 2, 3]

    def test_expected_values(self, rotor_offline_recommender: RotorOfflineRecommender) -> None:
        assert rotor_offline_recommender.offline_recommender_source == self.offline_recommender_source

    def test_de_json_none(self, client: Client) -> None:
        assert RotorOfflineRecommender.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RotorOfflineRecommender.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'offlineRecommenderSource': self.offline_recommender_source,
        }

        result = RotorOfflineRecommender.de_json(json_dict, client)

        assert result is not None
        assert result.offline_recommender_source == self.offline_recommender_source

    def test_equality(self) -> None:
        a = RotorOfflineRecommender(offline_recommender_source=self.offline_recommender_source)
        b = RotorOfflineRecommender(offline_recommender_source=[0])
        c = RotorOfflineRecommender(offline_recommender_source=self.offline_recommender_source)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
