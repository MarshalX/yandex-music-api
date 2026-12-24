from typing import Dict

from yandex_music import Client, JSONType, WordsAnalyticPayload, WordsCard, WordsCardAction, WordsCardSource


class TestWordsCard:
    id = 'fake-id'
    text = 'Тестовый текст'
    tags = ['DONATION']
    big_card_ids = ['fake-big-card-ids']

    def test_expected_values(
        self,
        words_card: WordsCard,
        words_analytic_payload: WordsAnalyticPayload,
        words_card_action: WordsCardAction,
        words_card_source: WordsCardSource,
    ) -> None:
        assert words_card.id == self.id
        assert words_card.text == self.text
        assert words_card.tags == self.tags
        assert words_card.action == words_card_action
        assert words_card.actions == [words_card_source]
        assert words_card.sources == [words_card_source]
        assert words_card.big_card_ids == self.big_card_ids
        assert words_card.analytic_payload == words_analytic_payload

    def test_de_json_none(self, client: Client) -> None:
        assert WordsCard.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsCard.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        words_analytic_payload: WordsAnalyticPayload,
        words_card_action: WordsCardAction,
        words_card_source: WordsCardSource,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'text': self.text,
            'tags': self.tags,
            'action': words_card_action.to_dict(),
            'actions': [words_card_source.to_dict()],
            'sources': [words_card_source.to_dict()],
            'bigCardIds': self.big_card_ids,
            'analyticPayload': words_analytic_payload.to_dict(),
        }

        result = WordsCard.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.text == self.text
        assert result.tags == self.tags
        assert result.action == words_card_action
        assert result.actions == [words_card_source]
        assert result.sources == [words_card_source]
        assert result.big_card_ids == self.big_card_ids
        assert result.analytic_payload == words_analytic_payload

    def test_equality(self) -> None:
        a = WordsCard(id=self.id, text=self.text)
        b = WordsCard(id=None, text=self.text)
        c = WordsCard(id=self.id, text=self.text)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
