from typing import Dict

from yandex_music import Client, Concert, JSONType, PlayerInformerConcert


class TestPlayerInformerConcert:
    def test_expected_values(self, player_informer_concert: PlayerInformerConcert, concert: Concert) -> None:
        assert player_informer_concert.concert == concert

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerConcert.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerConcert.de_list([], client) == []

    def test_de_json_all(self, client: Client, concert: Concert) -> None:
        json_dict: Dict[str, JSONType] = {
            'concert': concert.to_dict(),
        }

        result = PlayerInformerConcert.de_json(json_dict, client)

        assert result is not None
        assert result.concert == concert

    def test_equality(self, concert: Concert) -> None:
        a = PlayerInformerConcert(concert=concert)
        b = PlayerInformerConcert(concert=None)
        c = PlayerInformerConcert(concert=concert)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
