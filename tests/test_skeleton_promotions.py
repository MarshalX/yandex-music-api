from typing import Dict

from yandex_music import Client, JSONType, SkeletonPromotion, SkeletonPromotions


class TestSkeletonPromotions:
    def test_expected_values(
        self, skeleton_promotions: SkeletonPromotions, skeleton_promotion: SkeletonPromotion
    ) -> None:
        assert skeleton_promotions.promotions == [skeleton_promotion]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonPromotions.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_promotion: SkeletonPromotion) -> None:
        json_dict: Dict[str, JSONType] = {
            'promotions': [skeleton_promotion.to_dict()],
        }

        result = SkeletonPromotions.de_json(json_dict, client)

        assert result is not None
        assert result.promotions == [skeleton_promotion]

    def test_equality(self, skeleton_promotion: SkeletonPromotion) -> None:
        a = SkeletonPromotions(promotions=[skeleton_promotion])
        b = SkeletonPromotions(promotions=[])
        c = SkeletonPromotions(promotions=[skeleton_promotion])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
