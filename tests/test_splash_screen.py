from typing import Dict

from yandex_music import Client, JSONType, SplashScreen, SplashScreenData, SplashScreenRule


class TestSplashScreen:
    screen_id = 'screen_1'
    duration_ms = 3000
    is_vibration_enabled = False

    def test_expected_values(
        self, splash_screen: SplashScreen, splash_screen_data: SplashScreenData, splash_screen_rule: SplashScreenRule
    ) -> None:
        assert splash_screen.screen_id == self.screen_id
        assert splash_screen.data == splash_screen_data
        assert splash_screen.rule == splash_screen_rule
        assert splash_screen.duration_ms == self.duration_ms
        assert splash_screen.is_vibration_enabled is False

    def test_de_json_none(self, client: Client) -> None:
        assert SplashScreen.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SplashScreen.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'screenId': self.screen_id}

        result = SplashScreen.de_json(json_dict, client)

        assert result is not None
        assert result.screen_id == self.screen_id

    def test_de_json_all(
        self, client: Client, splash_screen_data: SplashScreenData, splash_screen_rule: SplashScreenRule
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'screenId': self.screen_id,
            'data': splash_screen_data.to_dict(),
            'rule': splash_screen_rule.to_dict(),
            'durationMs': self.duration_ms,
            'isVibrationEnabled': self.is_vibration_enabled,
        }

        result = SplashScreen.de_json(json_dict, client)

        assert result is not None
        assert result.screen_id == self.screen_id
        assert result.data == splash_screen_data
        assert result.rule == splash_screen_rule
        assert result.duration_ms == self.duration_ms
        assert result.is_vibration_enabled is False

    def test_equality(self) -> None:
        a = SplashScreen(screen_id=self.screen_id)
        b = SplashScreen(screen_id='other')
        c = SplashScreen(screen_id=self.screen_id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
