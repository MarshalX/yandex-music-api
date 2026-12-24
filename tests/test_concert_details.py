from typing import Dict

from yandex_music import Client, ConcertDetails, ConcertFeedItem, JSONType


class TestConcertDetails:
    title = 'Тестовая подборка'

    def test_expected_values(self, concert_details: ConcertDetails, concert_feed_item: ConcertFeedItem) -> None:
        assert concert_details.title == self.title
        assert concert_details.items == [concert_feed_item]

    def test_de_json_none(self, client: Client) -> None:
        assert ConcertDetails.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ConcertDetails.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'title': self.title}

        result = ConcertDetails.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title

    def test_de_json_all(self, client: Client, concert_feed_item: ConcertFeedItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'items': [concert_feed_item.to_dict()],
        }

        result = ConcertDetails.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.items == [concert_feed_item]

    def test_equality(self, concert_feed_item: ConcertFeedItem) -> None:
        a = ConcertDetails(title=self.title, items=[concert_feed_item])
        b = ConcertDetails(title='other', items=[concert_feed_item])
        c = ConcertDetails(title=self.title, items=[concert_feed_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
