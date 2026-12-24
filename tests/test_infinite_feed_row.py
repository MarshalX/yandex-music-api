from typing import Dict

from yandex_music import Client, InfiniteFeedEntity, InfiniteFeedRow, JSONType


class TestInfiniteFeedRow:
    row_id = 'fake-row-id'
    type = 'fake-type'
    type_for_from = 'fake-type-for-from'
    title = 'Тестовый заголовок'

    def test_expected_values(
        self, infinite_feed_row: InfiniteFeedRow, infinite_feed_entity: InfiniteFeedEntity
    ) -> None:
        assert infinite_feed_row.row_id == self.row_id
        assert infinite_feed_row.type == self.type
        assert infinite_feed_row.type_for_from == self.type_for_from
        assert infinite_feed_row.title == self.title
        assert infinite_feed_row.entities == [infinite_feed_entity]

    def test_de_json_none(self, client: Client) -> None:
        assert InfiniteFeedRow.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert InfiniteFeedRow.de_list([], client) == []

    def test_de_json_all(self, client: Client, infinite_feed_entity: InfiniteFeedEntity) -> None:
        json_dict: Dict[str, JSONType] = {
            'rowId': self.row_id,
            'type': self.type,
            'typeForFrom': self.type_for_from,
            'title': self.title,
            'entities': [infinite_feed_entity.to_dict()],
        }

        result = InfiniteFeedRow.de_json(json_dict, client)

        assert result is not None
        assert result.row_id == self.row_id
        assert result.type == self.type
        assert result.type_for_from == self.type_for_from
        assert result.title == self.title
        assert result.entities == [infinite_feed_entity]

    def test_equality(self) -> None:
        a = InfiniteFeedRow(row_id=self.row_id, type=self.type)
        b = InfiniteFeedRow(row_id=None, type=self.type)
        c = InfiniteFeedRow(row_id=self.row_id, type=self.type)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
