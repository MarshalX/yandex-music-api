from typing import Dict

from yandex_music import Client, JSONType, RecapAnimation


class TestRecapAnimation:
    type = 'fake-type'
    delay_ms = 18
    duration_ms = 21

    def test_expected_values(self, recap_animation: RecapAnimation) -> None:
        assert recap_animation.type == self.type
        assert recap_animation.delay_ms == self.delay_ms
        assert recap_animation.duration_ms == self.duration_ms

    def test_de_json_none(self, client: Client) -> None:
        assert RecapAnimation.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapAnimation.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'delayMs': self.delay_ms,
            'durationMs': self.duration_ms,
        }

        result = RecapAnimation.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.delay_ms == self.delay_ms
        assert result.duration_ms == self.duration_ms

    def test_equality(self) -> None:
        a = RecapAnimation(type=self.type, delay_ms=self.delay_ms, duration_ms=self.duration_ms)
        b = RecapAnimation(type=None, delay_ms=self.delay_ms, duration_ms=self.duration_ms)
        c = RecapAnimation(type=self.type, delay_ms=self.delay_ms, duration_ms=self.duration_ms)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
