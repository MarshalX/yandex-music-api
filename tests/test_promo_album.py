from typing import Dict

from yandex_music import Client, JSONType, PromoAlbum


class TestPromoAlbum:
    active = True

    def test_expected_values(self, promo_album: PromoAlbum) -> None:
        assert promo_album.active is self.active

    def test_de_json_none(self, client: Client) -> None:
        assert PromoAlbum.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromoAlbum.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'active': self.active,
        }

        result = PromoAlbum.de_json(json_dict, client)

        assert result is not None
        assert result.active is self.active

    def test_equality(self) -> None:
        a = PromoAlbum(active=self.active)
        b = PromoAlbum(active=None)
        c = PromoAlbum(active=self.active)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
