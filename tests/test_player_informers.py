from typing import Dict

from yandex_music import Client, JSONType, PlayerInformerEntry, PlayerInformers


class TestPlayerInformers:
    def test_expected_values(
        self, player_informers: PlayerInformers, player_informer_entry: PlayerInformerEntry
    ) -> None:
        assert player_informers.informers == [player_informer_entry]

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformers.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformers.de_list([], client) == []

    def test_de_json_all(self, client: Client, player_informer_entry: PlayerInformerEntry) -> None:
        json_dict: Dict[str, JSONType] = {
            'informers': [player_informer_entry.to_dict()],
        }

        result = PlayerInformers.de_json(json_dict, client)

        assert result is not None
        assert result.informers == [player_informer_entry]

    def test_equality(self, player_informer_entry: PlayerInformerEntry) -> None:
        a = PlayerInformers(informers=[player_informer_entry])
        b = PlayerInformers(informers=None)
        c = PlayerInformers(informers=[player_informer_entry])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
