from typing import Dict

from yandex_music import Album, AlbumChartItem, ChartPosition, Client, JSONType


class TestAlbumChartItem:
    block_entity_data_id = 'fake-block-entity-data-id'

    def test_expected_values(
        self, album_chart_item: AlbumChartItem, album: Album, chart_position: ChartPosition
    ) -> None:
        assert album_chart_item.album == album
        assert album_chart_item.chart_position == chart_position
        assert album_chart_item.block_entity_data_id == self.block_entity_data_id

    def test_de_json_none(self, client: Client) -> None:
        assert AlbumChartItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert AlbumChartItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, album: Album, chart_position: ChartPosition) -> None:
        json_dict: Dict[str, JSONType] = {
            'album': album.to_dict(),
            'chartPosition': chart_position.to_dict(),
            'blockEntityDataId': self.block_entity_data_id,
        }

        result = AlbumChartItem.de_json(json_dict, client)

        assert result is not None
        assert result.album == album
        assert result.chart_position == chart_position
        assert result.block_entity_data_id == self.block_entity_data_id

    def test_equality(self, album: Album, chart_position: ChartPosition) -> None:
        a = AlbumChartItem(album=album, chart_position=chart_position)
        b = AlbumChartItem(album=None, chart_position=chart_position)
        c = AlbumChartItem(album=album, chart_position=chart_position)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
