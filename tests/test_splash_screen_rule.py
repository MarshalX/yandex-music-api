from typing import Dict

from yandex_music import Client, JSONType, SplashScreenRule


class TestSplashScreenRule:
    type = 'timeout'
    timeout_ms = 60000

    def test_expected_values(self, splash_screen_rule: SplashScreenRule) -> None:
        assert splash_screen_rule.type == self.type
        assert splash_screen_rule.timeout_ms == self.timeout_ms

    def test_de_json_none(self, client: Client) -> None:
        assert SplashScreenRule.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SplashScreenRule.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'type': self.type}

        result = SplashScreenRule.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'timeoutMs': self.timeout_ms,
        }

        result = SplashScreenRule.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.timeout_ms == self.timeout_ms

    def test_equality(self) -> None:
        a = SplashScreenRule(type=self.type, timeout_ms=self.timeout_ms)
        b = SplashScreenRule(type='other', timeout_ms=self.timeout_ms)
        c = SplashScreenRule(type=self.type, timeout_ms=self.timeout_ms)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
