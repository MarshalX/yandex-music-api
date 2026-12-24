from typing import Dict

from yandex_music import Client, JSONType, WordsCardFeedback


class TestWordsCardFeedback:
    id = 'fake-id'
    big_card_id = 'fake-big-card-id'
    feedback_state = 'like'

    def test_expected_values(self, words_card_feedback: WordsCardFeedback) -> None:
        assert words_card_feedback.id == self.id
        assert words_card_feedback.big_card_id == self.big_card_id
        assert words_card_feedback.feedback_state == self.feedback_state

    def test_de_json_none(self, client: Client) -> None:
        assert WordsCardFeedback.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsCardFeedback.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'bigCardId': self.big_card_id,
            'feedbackState': self.feedback_state,
        }

        result = WordsCardFeedback.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.big_card_id == self.big_card_id
        assert result.feedback_state == self.feedback_state

    def test_equality(self) -> None:
        a = WordsCardFeedback(id=self.id, big_card_id=self.big_card_id, feedback_state=self.feedback_state)
        b = WordsCardFeedback(id=None, big_card_id=self.big_card_id, feedback_state=self.feedback_state)
        c = WordsCardFeedback(id=self.id, big_card_id=self.big_card_id, feedback_state=self.feedback_state)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
