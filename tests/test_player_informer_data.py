from typing import Dict

from yandex_music import Client, JSONType, PlayerInformerData, PlayerInformerImage


class TestPlayerInformerData:
    text = 'Тестовый текст'
    link_url = 'https://example.com/link_url'

    def test_expected_values(
        self, player_informer_data: PlayerInformerData, player_informer_image: PlayerInformerImage
    ) -> None:
        assert player_informer_data.text == self.text
        assert player_informer_data.link_url == self.link_url
        assert player_informer_data.image == player_informer_image

    def test_de_json_none(self, client: Client) -> None:
        assert PlayerInformerData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PlayerInformerData.de_list([], client) == []

    def test_de_json_all(self, client: Client, player_informer_image: PlayerInformerImage) -> None:
        json_dict: Dict[str, JSONType] = {
            'text': self.text,
            'linkUrl': self.link_url,
            'image': player_informer_image.to_dict(),
        }

        result = PlayerInformerData.de_json(json_dict, client)

        assert result is not None
        assert result.text == self.text
        assert result.link_url == self.link_url
        assert result.image == player_informer_image

    def test_equality(self) -> None:
        a = PlayerInformerData(text=self.text, link_url=self.link_url)
        b = PlayerInformerData(text=None, link_url=self.link_url)
        c = PlayerInformerData(text=self.text, link_url=self.link_url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
