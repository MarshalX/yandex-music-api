from typing import Dict

from yandex_music import Client, CollectionWaveItem, CollectionWaves, JSONType


class TestCollectionWaves:
    next_page_token = 'fake-page-token'

    def test_expected_values(self, collection_waves: CollectionWaves, collection_wave_item: CollectionWaveItem) -> None:
        assert collection_waves.content == [collection_wave_item]
        assert collection_waves.next_page_token == self.next_page_token

    def test_de_json_none(self, client: Client) -> None:
        assert CollectionWaves.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert CollectionWaves.de_list([], client) == []

    def test_de_json_all(self, client: Client, collection_wave_item: CollectionWaveItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'content': [collection_wave_item.to_dict()],
            'nextPageToken': self.next_page_token,
        }

        result = CollectionWaves.de_json(json_dict, client)

        assert result is not None
        assert result.content == [collection_wave_item]
        assert result.next_page_token == self.next_page_token

    def test_equality(self, collection_wave_item: CollectionWaveItem) -> None:
        a = CollectionWaves(content=[collection_wave_item], next_page_token=self.next_page_token)
        b = CollectionWaves(content=[collection_wave_item], next_page_token='other')
        c = CollectionWaves(content=[collection_wave_item], next_page_token=self.next_page_token)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
