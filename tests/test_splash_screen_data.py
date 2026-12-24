from typing import Dict

from yandex_music import Client, DivLayout, JSONType, SplashScreenData


class TestSplashScreenData:
    def test_expected_values(self, splash_screen_data: SplashScreenData, div_layout: DivLayout) -> None:
        assert splash_screen_data.div == div_layout

    def test_de_json_none(self, client: Client) -> None:
        assert SplashScreenData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SplashScreenData.de_list([], client) == []

    def test_de_json_required(self, client: Client, div_layout: DivLayout) -> None:
        json_dict: Dict[str, JSONType] = {'div': div_layout.to_dict()}

        result = SplashScreenData.de_json(json_dict, client)

        assert result is not None
        assert result.div == div_layout

    def test_de_json_all(self, client: Client, div_layout: DivLayout) -> None:
        json_dict: Dict[str, JSONType] = {
            'div': div_layout.to_dict(),
        }

        result = SplashScreenData.de_json(json_dict, client)

        assert result is not None
        assert result.div == div_layout

    def test_equality(self, div_layout: DivLayout) -> None:
        a = SplashScreenData(div=div_layout)
        b = SplashScreenData(div=None)
        c = SplashScreenData(div=div_layout)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
