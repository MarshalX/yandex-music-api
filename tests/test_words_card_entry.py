from typing import Dict

from yandex_music import Client, JSONType, WordsCard, WordsCardEntry


class TestWordsCardEntry:
    feedback_state = 'like'

    def test_expected_values(self, words_card_entry: WordsCardEntry, words_card: WordsCard) -> None:
        assert words_card_entry.card == words_card
        assert words_card_entry.feedback_state == self.feedback_state

    def test_de_json_none(self, client: Client) -> None:
        assert WordsCardEntry.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsCardEntry.de_list([], client) == []

    def test_de_json_all(self, client: Client, words_card: WordsCard) -> None:
        json_dict: Dict[str, JSONType] = {
            'card': words_card.to_dict(),
            'feedbackState': self.feedback_state,
        }

        result = WordsCardEntry.de_json(json_dict, client)

        assert result is not None
        assert result.card == words_card
        assert result.feedback_state == self.feedback_state

    def test_equality(self, words_card: WordsCard) -> None:
        a = WordsCardEntry(card=words_card, feedback_state=self.feedback_state)
        b = WordsCardEntry(card=None, feedback_state=self.feedback_state)
        c = WordsCardEntry(card=words_card, feedback_state=self.feedback_state)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
