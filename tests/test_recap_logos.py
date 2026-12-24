from typing import Dict

from yandex_music import Client, JSONType, RecapLogos


class TestRecapLogos:
    card = 'https://example.com/card'
    portrait = 'https://example.com/portrait'
    landscape = 'https://example.com/landscape'

    def test_expected_values(self, recap_logos: RecapLogos) -> None:
        assert recap_logos.card == self.card
        assert recap_logos.portrait == self.portrait
        assert recap_logos.landscape == self.landscape

    def test_de_json_none(self, client: Client) -> None:
        assert RecapLogos.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapLogos.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'card': self.card,
            'portrait': self.portrait,
            'landscape': self.landscape,
        }

        result = RecapLogos.de_json(json_dict, client)

        assert result is not None
        assert result.card == self.card
        assert result.portrait == self.portrait
        assert result.landscape == self.landscape

    def test_equality(self) -> None:
        a = RecapLogos(card=self.card, portrait=self.portrait, landscape=self.landscape)
        b = RecapLogos(card=None, portrait=self.portrait, landscape=self.landscape)
        c = RecapLogos(card=self.card, portrait=self.portrait, landscape=self.landscape)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
