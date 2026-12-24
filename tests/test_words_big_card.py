from typing import Dict

from yandex_music import Client, JSONType, WordsBigCard, WordsCardSource


class TestWordsBigCard:
    id = 'fake-id'
    text = 'Тестовый текст'

    def test_expected_values(self, words_big_card: WordsBigCard, words_card_source: WordsCardSource) -> None:
        assert words_big_card.id == self.id
        assert words_big_card.text == self.text
        assert words_big_card.actions == [words_card_source]

    def test_de_json_none(self, client: Client) -> None:
        assert WordsBigCard.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsBigCard.de_list([], client) == []

    def test_de_json_all(self, client: Client, words_card_source: WordsCardSource) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'text': self.text,
            'actions': [words_card_source.to_dict()],
        }

        result = WordsBigCard.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.text == self.text
        assert result.actions == [words_card_source]

    def test_equality(self) -> None:
        a = WordsBigCard(id=self.id, text=self.text)
        b = WordsBigCard(id=None, text=self.text)
        c = WordsBigCard(id=self.id, text=self.text)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
