from typing import Dict

from yandex_music import Client, JSONType, PromoCardWave


class TestPromoCardWave:
    title = 'Тестовый заголовок'
    station = 'fake-station'
    image_url = 'https://example.com/image_url'

    def test_expected_values(self, promo_card_wave: PromoCardWave) -> None:
        assert promo_card_wave.title == self.title
        assert promo_card_wave.station == self.station
        assert promo_card_wave.image_url == self.image_url

    def test_de_json_none(self, client: Client) -> None:
        assert PromoCardWave.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoCardWave.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'station': self.station,
            'imageUrl': self.image_url,
        }

        result = PromoCardWave.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.station == self.station
        assert result.image_url == self.image_url

    def test_equality(self) -> None:
        a = PromoCardWave(title=self.title, station=self.station)
        b = PromoCardWave(title=None, station=self.station)
        c = PromoCardWave(title=self.title, station=self.station)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
