from typing import Dict

from yandex_music import Client, JSONType, Q2vSuggestionFeedback


class TestQ2vSuggestionFeedback:
    type = 'CLICK'
    query = 'спокойный рок'
    suggestions_request_id = 'request-1'
    position = 0
    timestamp = '2024-01-01T12:00:00.000Z'

    def test_expected_values(self, q2v_suggestion_feedback: Q2vSuggestionFeedback) -> None:
        assert q2v_suggestion_feedback.type == self.type
        assert q2v_suggestion_feedback.query == self.query
        assert q2v_suggestion_feedback.suggestions_request_id == self.suggestions_request_id
        assert q2v_suggestion_feedback.position == self.position
        assert q2v_suggestion_feedback.timestamp == self.timestamp

    def test_de_json_none(self, client: Client) -> None:
        assert Q2vSuggestionFeedback.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Q2vSuggestionFeedback.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'query': self.query,
            'suggestionsRequestId': self.suggestions_request_id,
            'position': self.position,
            'timestamp': self.timestamp,
        }

        result = Q2vSuggestionFeedback.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.query == self.query
        assert result.suggestions_request_id == self.suggestions_request_id
        assert result.position == self.position
        assert result.timestamp == self.timestamp

    def test_equality(self) -> None:
        a = Q2vSuggestionFeedback(
            type=self.type,
            query=self.query,
            suggestions_request_id=self.suggestions_request_id,
            position=self.position,
            timestamp=self.timestamp,
        )
        b = Q2vSuggestionFeedback(
            type='other',
            query=self.query,
            suggestions_request_id=self.suggestions_request_id,
            position=self.position,
            timestamp=self.timestamp,
        )
        c = Q2vSuggestionFeedback(
            type=self.type,
            query=self.query,
            suggestions_request_id=self.suggestions_request_id,
            position=self.position,
            timestamp=self.timestamp,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
