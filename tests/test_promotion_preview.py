from typing import Dict

from yandex_music import Client, JSONType, Promotion, PromotionPreview


class TestPromotionPreview:
    def test_expected_values(self, promotion_preview: PromotionPreview, promotion: Promotion) -> None:
        assert promotion_preview.data == promotion

    def test_de_json_none(self, client: Client) -> None:
        assert PromotionPreview.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert PromotionPreview.de_list([], client) == []

    def test_de_json_all(self, client: Client, promotion: Promotion) -> None:
        json_dict: Dict[str, JSONType] = {
            'data': promotion.to_dict(),
        }

        result = PromotionPreview.de_json(json_dict, client)

        assert result is not None
        assert result.data == promotion

    def test_equality(self, promotion: Promotion) -> None:
        a = PromotionPreview(data=promotion)
        b = PromotionPreview(data=None)
        c = PromotionPreview(data=promotion)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
