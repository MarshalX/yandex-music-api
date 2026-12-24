from typing import Dict

from yandex_music import Client, JSONType, WordsViewedBigCard


class TestWordsViewedBigCard:
    card_id = 'fake-card-id'
    big_card_ids = ['fake-big-card-ids']

    def test_expected_values(self, words_viewed_big_card: WordsViewedBigCard) -> None:
        assert words_viewed_big_card.card_id == self.card_id
        assert words_viewed_big_card.big_card_ids == self.big_card_ids

    def test_de_json_none(self, client: Client) -> None:
        assert WordsViewedBigCard.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsViewedBigCard.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'cardId': self.card_id,
            'bigCardIds': self.big_card_ids,
        }

        result = WordsViewedBigCard.de_json(json_dict, client)

        assert result is not None
        assert result.card_id == self.card_id
        assert result.big_card_ids == self.big_card_ids

    def test_equality(self) -> None:
        a = WordsViewedBigCard(card_id=self.card_id, big_card_ids=self.big_card_ids)
        b = WordsViewedBigCard(card_id=None, big_card_ids=self.big_card_ids)
        c = WordsViewedBigCard(card_id=self.card_id, big_card_ids=self.big_card_ids)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
