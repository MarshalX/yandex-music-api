from typing import Dict

from yandex_music import Client, JSONType, WordsActionPayload, WordsCardSource


class TestWordsCardSource:
    title = 'Тестовый заголовок'
    url = 'https://example.com/url'
    favicon_url = 'https://example.com/favicon_url'
    view_browser = True

    def test_expected_values(
        self, words_card_source: WordsCardSource, words_action_payload: WordsActionPayload
    ) -> None:
        assert words_card_source.title == self.title
        assert words_card_source.url == self.url
        assert words_card_source.favicon_url == self.favicon_url
        assert words_card_source.view_browser is self.view_browser
        assert words_card_source.payload == words_action_payload

    def test_de_json_none(self, client: Client) -> None:
        assert WordsCardSource.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WordsCardSource.de_list([], client) == []

    def test_de_json_all(self, client: Client, words_action_payload: WordsActionPayload) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'url': self.url,
            'faviconUrl': self.favicon_url,
            'viewBrowser': self.view_browser,
            'payload': words_action_payload.to_dict(),
        }

        result = WordsCardSource.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.url == self.url
        assert result.favicon_url == self.favicon_url
        assert result.view_browser is self.view_browser
        assert result.payload == words_action_payload

    def test_equality(self) -> None:
        a = WordsCardSource(title=self.title, url=self.url)
        b = WordsCardSource(title=None, url=self.url)
        c = WordsCardSource(title=self.title, url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
