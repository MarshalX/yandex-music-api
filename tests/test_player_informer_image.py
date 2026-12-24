from typing import Dict

from yandex_music import Client, JSONType, PlayerInformerImage


class TestPlayerInformerImage:
    url = 'https://example.com/url'
    is_tintable = True

    def test_expected_values(self, player_informer_image: PlayerInformerImage) -> None:
        assert player_informer_image.url == self.url
        assert player_informer_image.is_tintable is self.is_tintable

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerImage.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerImage.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'url': self.url,
            'isTintable': self.is_tintable,
        }

        result = PlayerInformerImage.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url
        assert result.is_tintable is self.is_tintable

    def test_equality(self) -> None:
        a = PlayerInformerImage(url=self.url, is_tintable=self.is_tintable)
        b = PlayerInformerImage(url=None, is_tintable=self.is_tintable)
        c = PlayerInformerImage(url=self.url, is_tintable=self.is_tintable)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
