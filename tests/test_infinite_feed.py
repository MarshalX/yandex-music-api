from typing import Dict

from yandex_music import Client, InfiniteFeed, InfiniteFeedRow, JSONType


class TestInfiniteFeed:
    batch_number = 22
    has_next_batch = True
    pumpkin = True

    def test_expected_values(self, infinite_feed: InfiniteFeed, infinite_feed_row: InfiniteFeedRow) -> None:
        assert infinite_feed.batch_number == self.batch_number
        assert infinite_feed.has_next_batch is self.has_next_batch
        assert infinite_feed.rows == [infinite_feed_row]
        assert infinite_feed.pumpkin is self.pumpkin

    def test_de_json_none(self, client: Client) -> None:
        assert InfiniteFeed.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert InfiniteFeed.de_list([], client) == []

    def test_de_json_all(self, client: Client, infinite_feed_row: InfiniteFeedRow) -> None:
        json_dict: Dict[str, JSONType] = {
            'batchNumber': self.batch_number,
            'hasNextBatch': self.has_next_batch,
            'rows': [infinite_feed_row.to_dict()],
            'pumpkin': self.pumpkin,
        }

        result = InfiniteFeed.de_json(json_dict, client)

        assert result is not None
        assert result.batch_number == self.batch_number
        assert result.has_next_batch is self.has_next_batch
        assert result.rows == [infinite_feed_row]
        assert result.pumpkin is self.pumpkin

    def test_equality(self, infinite_feed_row: InfiniteFeedRow) -> None:
        a = InfiniteFeed(batch_number=self.batch_number, rows=[infinite_feed_row])
        b = InfiniteFeed(batch_number=None, rows=[infinite_feed_row])
        c = InfiniteFeed(batch_number=self.batch_number, rows=[infinite_feed_row])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
