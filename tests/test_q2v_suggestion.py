from typing import Dict

from yandex_music import Client, JSONType, Q2vSuggestion


class TestQ2vSuggestion:
    query = 'тестовый запрос'

    def test_expected_values(self, q2v_suggestion: Q2vSuggestion) -> None:
        assert q2v_suggestion.query == self.query

    def test_de_json_none(self, client: Client) -> None:
        assert Q2vSuggestion.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'query': self.query,
        }

        result = Q2vSuggestion.de_json(json_dict, client)

        assert result is not None
        assert result.query == self.query

    def test_equality(self) -> None:
        a = Q2vSuggestion(query=self.query)
        b = Q2vSuggestion(query='other')
        c = Q2vSuggestion(query=self.query)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
