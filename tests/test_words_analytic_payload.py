from typing import Dict

from yandex_music import Client, JSONType, WordsAnalyticPayload


class TestWordsAnalyticPayload:
    object_type = 'fake-object-type'
    object_id = 'fake-object-id'

    def test_expected_values(self, words_analytic_payload: WordsAnalyticPayload) -> None:
        assert words_analytic_payload.object_type == self.object_type
        assert words_analytic_payload.object_id == self.object_id

    def test_de_json_none(self, client: Client) -> None:
        assert WordsAnalyticPayload.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsAnalyticPayload.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'objectType': self.object_type,
            'objectId': self.object_id,
        }

        result = WordsAnalyticPayload.de_json(json_dict, client)

        assert result is not None
        assert result.object_type == self.object_type
        assert result.object_id == self.object_id

    def test_equality(self) -> None:
        a = WordsAnalyticPayload(object_type=self.object_type, object_id=self.object_id)
        b = WordsAnalyticPayload(object_type=None, object_id=self.object_id)
        c = WordsAnalyticPayload(object_type=self.object_type, object_id=self.object_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
