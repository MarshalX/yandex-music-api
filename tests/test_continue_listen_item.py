from typing import Dict

from yandex_music import Client, ContinueListenItem, ContinueListenItemData, JSONType


class TestContinueListenItem:
    type = 'album'

    def test_expected_values(
        self, continue_listen_item: ContinueListenItem, continue_listen_item_data: ContinueListenItemData
    ) -> None:
        assert continue_listen_item.type == self.type
        assert continue_listen_item.data == continue_listen_item_data

    def test_de_json_none(self, client: Client) -> None:
        assert ContinueListenItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ContinueListenItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, continue_listen_item_data: ContinueListenItemData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': continue_listen_item_data.to_dict(),
        }

        result = ContinueListenItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == continue_listen_item_data

    def test_equality(self, continue_listen_item_data: ContinueListenItemData) -> None:
        a = ContinueListenItem(type=self.type, data=continue_listen_item_data)
        b = ContinueListenItem(type=None, data=continue_listen_item_data)
        c = ContinueListenItem(type=self.type, data=continue_listen_item_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
