from typing import Dict

from yandex_music import Client, JSONType, WordsBigCardContext


class TestWordsBigCardContext:
    big_card_id = 'fake-big-card-id'
    track_id = 'fake-track-id'
    card_id = 'fake-card-id'

    def test_expected_values(self, words_big_card_context: WordsBigCardContext) -> None:
        assert words_big_card_context.big_card_id == self.big_card_id
        assert words_big_card_context.track_id == self.track_id
        assert words_big_card_context.card_id == self.card_id

    def test_de_json_none(self, client: Client) -> None:
        assert WordsBigCardContext.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsBigCardContext.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'bigCardId': self.big_card_id,
            'trackId': self.track_id,
            'cardId': self.card_id,
        }

        result = WordsBigCardContext.de_json(json_dict, client)

        assert result is not None
        assert result.big_card_id == self.big_card_id
        assert result.track_id == self.track_id
        assert result.card_id == self.card_id

    def test_equality(self) -> None:
        a = WordsBigCardContext(big_card_id=self.big_card_id, track_id=self.track_id, card_id=self.card_id)
        b = WordsBigCardContext(big_card_id=None, track_id=self.track_id, card_id=self.card_id)
        c = WordsBigCardContext(big_card_id=self.big_card_id, track_id=self.track_id, card_id=self.card_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
