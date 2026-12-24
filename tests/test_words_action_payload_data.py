from typing import Dict

from yandex_music import Client, JSONType, WordsActionPayloadData


class TestWordsActionPayloadData:
    replica_text = 'fake-replica-text'

    def test_expected_values(self, words_action_payload_data: WordsActionPayloadData) -> None:
        assert words_action_payload_data.replica_text == self.replica_text

    def test_de_json_none(self, client: Client) -> None:
        assert WordsActionPayloadData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsActionPayloadData.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'replicaText': self.replica_text,
        }

        result = WordsActionPayloadData.de_json(json_dict, client)

        assert result is not None
        assert result.replica_text == self.replica_text

    def test_equality(self) -> None:
        a = WordsActionPayloadData(replica_text=self.replica_text)
        b = WordsActionPayloadData(replica_text=None)
        c = WordsActionPayloadData(replica_text=self.replica_text)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
