from typing import Dict

from yandex_music import Client, JSONType, WordsCardAction


class TestWordsCardAction:
    title = 'Тестовый заголовок'
    link = 'https://example.com/link'
    weblink = 'https://example.com/weblink'
    deeplink = 'yandexmusic://example'
    view_browser = True

    def test_expected_values(self, words_card_action: WordsCardAction) -> None:
        assert words_card_action.title == self.title
        assert words_card_action.link == self.link
        assert words_card_action.weblink == self.weblink
        assert words_card_action.deeplink == self.deeplink
        assert words_card_action.view_browser is self.view_browser

    def test_de_json_none(self, client: Client) -> None:
        assert WordsCardAction.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsCardAction.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'link': self.link,
            'weblink': self.weblink,
            'deeplink': self.deeplink,
            'viewBrowser': self.view_browser,
        }

        result = WordsCardAction.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.link == self.link
        assert result.weblink == self.weblink
        assert result.deeplink == self.deeplink
        assert result.view_browser is self.view_browser

    def test_equality(self) -> None:
        a = WordsCardAction(title=self.title, link=self.link)
        b = WordsCardAction(title=None, link=self.link)
        c = WordsCardAction(title=self.title, link=self.link)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
