from typing import Dict

from yandex_music import Client, JSONType, MainPageAction


class TestMainPageAction:
    deeplink = 'example://action'
    weblink = 'https://example.com/action'

    def test_expected_values(self, main_page_action: MainPageAction) -> None:
        assert main_page_action.deeplink == self.deeplink
        assert main_page_action.weblink == self.weblink

    def test_de_json_none(self, client: Client) -> None:
        assert MainPageAction.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert MainPageAction.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'deeplink': self.deeplink}

        result = MainPageAction.de_json(json_dict, client)

        assert result is not None
        assert result.deeplink == self.deeplink

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'deeplink': self.deeplink,
            'weblink': self.weblink,
        }

        result = MainPageAction.de_json(json_dict, client)

        assert result is not None
        assert result.deeplink == self.deeplink
        assert result.weblink == self.weblink

    def test_equality(self) -> None:
        a = MainPageAction(deeplink=self.deeplink, weblink=self.weblink)
        b = MainPageAction(deeplink='other', weblink=self.weblink)
        c = MainPageAction(deeplink=self.deeplink, weblink=self.weblink)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
