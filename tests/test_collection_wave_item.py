from typing import Dict

from yandex_music import Client, CollectionWaveData, CollectionWaveItem, JSONType


class TestCollectionWaveItem:
    type = 'liked_wave_item'

    def test_expected_values(
        self, collection_wave_item: CollectionWaveItem, collection_wave_data: CollectionWaveData
    ) -> None:
        assert collection_wave_item.type == self.type
        assert collection_wave_item.data == collection_wave_data

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionWaveItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionWaveItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, collection_wave_data: CollectionWaveData) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'data': collection_wave_data.to_dict(),
        }

        result = CollectionWaveItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.data == collection_wave_data

    def test_equality(self, collection_wave_data: CollectionWaveData) -> None:
        a = CollectionWaveItem(type=self.type, data=collection_wave_data)
        b = CollectionWaveItem(type='other', data=collection_wave_data)
        c = CollectionWaveItem(type=self.type, data=collection_wave_data)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
