from typing import Dict

from yandex_music import Client, JSONType, TrackWordsCards, WordsCardEntry


class TestTrackWordsCards:
    id = 'fake-id'
    type = 'fake-type'

    def test_expected_values(self, track_words_cards: TrackWordsCards, words_card_entry: WordsCardEntry) -> None:
        assert track_words_cards.id == self.id
        assert track_words_cards.type == self.type
        assert track_words_cards.cards == [words_card_entry]

    def test_de_json_none(self, client: Client) -> None:
        assert TrackWordsCards.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackWordsCards.de_list([], client) == []

    def test_de_json_all(self, client: Client, words_card_entry: WordsCardEntry) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'cards': [words_card_entry.to_dict()],
        }

        result = TrackWordsCards.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.cards == [words_card_entry]

    def test_equality(self, words_card_entry: WordsCardEntry) -> None:
        a = TrackWordsCards(id=self.id, cards=[words_card_entry])
        b = TrackWordsCards(id=None, cards=[words_card_entry])
        c = TrackWordsCards(id=self.id, cards=[words_card_entry])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
