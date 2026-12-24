from typing import Dict

from yandex_music import Client, JSONType, WordsActionPayload, WordsActionPayloadData


class TestWordsActionPayload:
    type = 'lumenSdk'

    def test_expected_values(
        self, words_action_payload: WordsActionPayload, words_action_payload_data: WordsActionPayloadData
    ) -> None:
        assert words_action_payload.type == self.type
        assert words_action_payload.data == words_action_payload_data

    def test_de_json_none(self, client: Client) -> None:
        assert WordsActionPayload.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsActionPayload.de_list([], client) == []

    def test_de_json_all(self, client: Client, words_action_payload_data: WordsActionPayloadData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': words_action_payload_data.to_dict(),
        }

        result = WordsActionPayload.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == words_action_payload_data

    def test_equality(self, words_action_payload_data: WordsActionPayloadData) -> None:
        a = WordsActionPayload(type=self.type, data=words_action_payload_data)
        b = WordsActionPayload(type=None, data=words_action_payload_data)
        c = WordsActionPayload(type=self.type, data=words_action_payload_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
