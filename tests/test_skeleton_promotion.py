from typing import Dict

from yandex_music import Client, JSONType, SkeletonPromotion, SkeletonViewAllAction


class TestSkeletonPromotion:
    feature_id = 'fake-feature-id'
    heading = 'Тестовый раздел'
    title = 'Тестовое промо'
    subtitle = 'Тестовое описание'
    image_url = 'example.com/promotion/%%'
    adv_disclaimer = 'Тестовый дисклеймер'

    def test_expected_values(
        self, skeleton_promotion: SkeletonPromotion, skeleton_view_all_action: SkeletonViewAllAction
    ) -> None:
        assert skeleton_promotion.feature_id == self.feature_id
        assert skeleton_promotion.heading == self.heading
        assert skeleton_promotion.title == self.title
        assert skeleton_promotion.subtitle == self.subtitle
        assert skeleton_promotion.image_url == self.image_url
        assert skeleton_promotion.adv_disclaimer == self.adv_disclaimer
        assert skeleton_promotion.action == skeleton_view_all_action

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonPromotion.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'featureId': self.feature_id,
            'heading': self.heading,
            'title': self.title,
            'subtitle': self.subtitle,
            'imageUrl': self.image_url,
            'advDisclaimer': self.adv_disclaimer,
            'action': skeleton_view_all_action.to_dict(),
        }

        result = SkeletonPromotion.de_json(json_dict, client)

        assert result is not None
        assert result.feature_id == self.feature_id
        assert result.heading == self.heading
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.image_url == self.image_url
        assert result.adv_disclaimer == self.adv_disclaimer
        assert result.action == skeleton_view_all_action

    def test_equality(self) -> None:
        a = SkeletonPromotion(feature_id=self.feature_id, title=self.title)
        b = SkeletonPromotion(feature_id='other', title=self.title)
        c = SkeletonPromotion(feature_id=self.feature_id, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
