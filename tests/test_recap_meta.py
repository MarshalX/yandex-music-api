from typing import Dict

from yandex_music import Client, JSONType, RecapMeta


class TestRecapMeta:
    color = '#a1b2c3'
    animation_delay = 15.5

    def test_expected_values(self, recap_meta: RecapMeta) -> None:
        assert recap_meta.color == self.color
        assert recap_meta.animation_delay == self.animation_delay

    def test_de_json_none(self, client: Client) -> None:
        assert RecapMeta.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapMeta.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'color': self.color,
            'animationDelay': self.animation_delay,
        }

        result = RecapMeta.de_json(json_dict, client)

        assert result is not None
        assert result.color == self.color
        assert result.animation_delay == self.animation_delay

    def test_equality(self) -> None:
        a = RecapMeta(color=self.color, animation_delay=self.animation_delay)
        b = RecapMeta(color=None, animation_delay=self.animation_delay)
        c = RecapMeta(color=self.color, animation_delay=self.animation_delay)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
