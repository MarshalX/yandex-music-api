from typing import Dict

from yandex_music import Client, JSONType, MainPageImage


class TestMainPageImage:
    url = 'https://example.com/image'

    def test_expected_values(self, main_page_image: MainPageImage) -> None:
        assert main_page_image.url == self.url

    def test_de_json_none(self, client: Client) -> None:
        assert MainPageImage.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert MainPageImage.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'url': self.url}

        result = MainPageImage.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'url': self.url,
        }

        result = MainPageImage.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url

    def test_equality(self) -> None:
        a = MainPageImage(url=self.url)
        b = MainPageImage(url='other')
        c = MainPageImage(url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
