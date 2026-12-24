from typing import Dict

from yandex_music import Client, DivLayout, DynamicPageScreen, JSONType


class TestDynamicPageScreen:
    layout = 'test_layout'

    def test_expected_values(self, dynamic_page_screen: DynamicPageScreen, div_layout: DivLayout) -> None:
        assert dynamic_page_screen.layout == self.layout
        assert dynamic_page_screen.div == div_layout

    def test_de_json_none(self, client: Client) -> None:
        assert DynamicPageScreen.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert DynamicPageScreen.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'layout': self.layout}

        result = DynamicPageScreen.de_json(json_dict, client)

        assert result is not None
        assert result.layout == self.layout

    def test_de_json_all(self, client: Client, div_layout: DivLayout) -> None:
        json_dict: Dict[str, JSONType] = {
            'layout': self.layout,
            'div': div_layout.to_dict(),
        }

        result = DynamicPageScreen.de_json(json_dict, client)

        assert result is not None
        assert result.layout == self.layout
        assert result.div == div_layout

    def test_equality(self, div_layout: DivLayout) -> None:
        a = DynamicPageScreen(layout=self.layout, div=div_layout)
        b = DynamicPageScreen(layout='other', div=div_layout)
        c = DynamicPageScreen(layout=self.layout, div=div_layout)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
