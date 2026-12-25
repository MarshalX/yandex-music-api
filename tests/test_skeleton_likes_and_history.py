from typing import Dict

from yandex_music import Client, JSONType, SkeletonCollectionCard, SkeletonLikesAndHistory


class TestSkeletonLikesAndHistory:
    def test_expected_values(
        self, skeleton_likes_and_history: SkeletonLikesAndHistory, skeleton_collection_card: SkeletonCollectionCard
    ) -> None:
        assert skeleton_likes_and_history.favorites == skeleton_collection_card
        assert skeleton_likes_and_history.history == skeleton_collection_card

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonLikesAndHistory.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_collection_card: SkeletonCollectionCard) -> None:
        json_dict: Dict[str, JSONType] = {
            'favorites': skeleton_collection_card.to_dict(),
            'history': skeleton_collection_card.to_dict(),
        }

        result = SkeletonLikesAndHistory.de_json(json_dict, client)

        assert result is not None
        assert result.favorites == skeleton_collection_card
        assert result.history == skeleton_collection_card

    def test_equality(self, skeleton_collection_card: SkeletonCollectionCard) -> None:
        a = SkeletonLikesAndHistory(favorites=skeleton_collection_card, history=skeleton_collection_card)
        b = SkeletonLikesAndHistory(favorites=None, history=skeleton_collection_card)
        c = SkeletonLikesAndHistory(favorites=skeleton_collection_card, history=skeleton_collection_card)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
