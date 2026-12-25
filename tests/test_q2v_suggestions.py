from typing import Dict

from yandex_music import Client, JSONType, Q2vSuggestion, Q2vSuggestions


class TestQ2vSuggestions:
    suggestions_request_id = 'fake-request-id'

    def test_expected_values(self, q2v_suggestions: Q2vSuggestions, q2v_suggestion: Q2vSuggestion) -> None:
        assert q2v_suggestions.suggestions_request_id == self.suggestions_request_id
        assert q2v_suggestions.items == [q2v_suggestion]

    def test_de_json_none(self, client: Client) -> None:
        assert Q2vSuggestions.de_json({}, client) is None

    def test_de_json_all(self, client: Client, q2v_suggestion: Q2vSuggestion) -> None:
        json_dict: Dict[str, JSONType] = {
            'suggestionsRequestId': self.suggestions_request_id,
            'items': [q2v_suggestion.to_dict()],
        }

        result = Q2vSuggestions.de_json(json_dict, client)

        assert result is not None
        assert result.suggestions_request_id == self.suggestions_request_id
        assert result.items == [q2v_suggestion]

    def test_equality(self, q2v_suggestion: Q2vSuggestion) -> None:
        a = Q2vSuggestions(suggestions_request_id=self.suggestions_request_id, items=[q2v_suggestion])
        b = Q2vSuggestions(suggestions_request_id='other', items=[q2v_suggestion])
        c = Q2vSuggestions(suggestions_request_id=self.suggestions_request_id, items=[q2v_suggestion])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
