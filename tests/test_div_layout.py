from typing import Dict

from yandex_music import Client, DivLayout, JSONType


class TestDivLayout:
    card: Dict[str, JSONType] = {'log_id': 'test_card'}
    templates: Dict[str, JSONType] = {'test_template': {'type': 'text'}}

    def test_expected_values(self, div_layout: DivLayout) -> None:
        assert div_layout.card == self.card
        assert div_layout.templates == self.templates

    def test_de_json_none(self, client: Client) -> None:
        assert DivLayout.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DivLayout.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'card': self.card}

        result = DivLayout.de_json(json_dict, client)

        assert result is not None
        assert result.card == self.card

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'card': self.card,
            'templates': self.templates,
        }

        result = DivLayout.de_json(json_dict, client)

        assert result is not None
        assert result.card == self.card
        assert result.templates == self.templates

    def test_equality(self) -> None:
        a = DivLayout(card=self.card, templates=self.templates)
        b = DivLayout(card={'log_id': 'other'}, templates=self.templates)
        c = DivLayout(card=self.card, templates=self.templates)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
