from typing import Dict

from yandex_music import Client, JSONType, PlayerInformerAnalytics


class TestPlayerInformerAnalytics:
    segment = 'fake-segment'

    def test_expected_values(self, player_informer_analytics: PlayerInformerAnalytics) -> None:
        assert player_informer_analytics.segment == self.segment

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerAnalytics.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerAnalytics.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'segment': self.segment,
        }

        result = PlayerInformerAnalytics.de_json(json_dict, client)

        assert result is not None
        assert result.segment == self.segment

    def test_equality(self) -> None:
        a = PlayerInformerAnalytics(segment=self.segment)
        b = PlayerInformerAnalytics(segment=None)
        c = PlayerInformerAnalytics(segment=self.segment)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
