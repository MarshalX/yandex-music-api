from typing import Dict

from yandex_music import Client, ConcertFeedItemData, JSONType, SkeletonConcerts


class TestSkeletonConcerts:
    def test_expected_values(
        self, skeleton_concerts: SkeletonConcerts, concert_feed_item_data: ConcertFeedItemData
    ) -> None:
        assert skeleton_concerts.concerts == [concert_feed_item_data]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonConcerts.de_json({}, client) is None

    def test_de_json_all(self, client: Client, concert_feed_item_data: ConcertFeedItemData) -> None:
        json_dict: Dict[str, JSONType] = {
            'concerts': [concert_feed_item_data.to_dict()],
        }

        result = SkeletonConcerts.de_json(json_dict, client)

        assert result is not None
        assert result.concerts == [concert_feed_item_data]

    def test_equality(self, concert_feed_item_data: ConcertFeedItemData) -> None:
        a = SkeletonConcerts(concerts=[concert_feed_item_data])
        b = SkeletonConcerts(concerts=[])
        c = SkeletonConcerts(concerts=[concert_feed_item_data])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
