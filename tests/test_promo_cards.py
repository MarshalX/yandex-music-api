from typing import Dict

from yandex_music import Client, JSONType, PromoCard, PromoCards


class TestPromoCards:
    def test_expected_values(self, promo_cards: PromoCards, promo_card: PromoCard) -> None:
        assert promo_cards.cards == [promo_card]

    def test_de_json_none(self, client: Client) -> None:
        assert PromoCards.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoCards.de_list([], client) == []

    def test_de_json_all(self, client: Client, promo_card: PromoCard) -> None:
        json_dict: Dict[str, JSONType] = {
            'cards': [promo_card.to_dict()],
        }

        result = PromoCards.de_json(json_dict, client)

        assert result is not None
        assert result.cards == [promo_card]

    def test_equality(self, promo_card: PromoCard) -> None:
        a = PromoCards(cards=[promo_card])
        b = PromoCards(cards=None)
        c = PromoCards(cards=[promo_card])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
