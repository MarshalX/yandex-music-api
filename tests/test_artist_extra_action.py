from typing import Dict

from yandex_music import ArtistExtraAction, Client, JSONType


class TestArtistExtraAction:
    type = 'donation'
    title = 'Тестовая кнопка'
    color = '#123456'
    url = 'https://example.com/donate/100500'
    view_browser = True

    def test_expected_values(self, artist_extra_action: ArtistExtraAction) -> None:
        assert artist_extra_action.type == self.type
        assert artist_extra_action.title == self.title
        assert artist_extra_action.color == self.color
        assert artist_extra_action.url == self.url
        assert artist_extra_action.view_browser == self.view_browser

    def test_de_json_none(self, client: Client) -> None:
        assert ArtistExtraAction.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'title': self.title,
            'color': self.color,
            'url': self.url,
            'viewBrowser': self.view_browser,
        }
        obj = ArtistExtraAction.de_json(json_dict, client)
        assert obj is not None

        assert obj.type == self.type
        assert obj.title == self.title
        assert obj.color == self.color
        assert obj.url == self.url
        assert obj.view_browser == self.view_browser

    def test_equality(self) -> None:
        a = ArtistExtraAction(type=self.type, title=self.title, url=self.url)
        b = ArtistExtraAction(type='default', title=self.title, url=self.url)
        c = ArtistExtraAction(type=self.type, title=self.title, url=self.url, color='#000000')

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
