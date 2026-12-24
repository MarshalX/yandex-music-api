from typing import Dict

from yandex_music import AlbumChart, AlbumChartItem, Client, JSONType


class TestAlbumChart:
    chart_type = 'fake-chart-type'
    type_for_from = 'fake-type-for-from'
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'
    background_image_url = 'https://example.com/background_image_url'
    background_video_url = 'https://example.com/background_video_url'
    background_video_id = 'fake-background-video-id'

    def test_expected_values(self, album_chart: AlbumChart, album_chart_item: AlbumChartItem) -> None:
        assert album_chart.chart_type == self.chart_type
        assert album_chart.type_for_from == self.type_for_from
        assert album_chart.title == self.title
        assert album_chart.description == self.description
        assert album_chart.chart_positions == [album_chart_item]
        assert album_chart.background_image_url == self.background_image_url
        assert album_chart.background_video_url == self.background_video_url
        assert album_chart.background_video_id == self.background_video_id

    def test_de_json_none(self, client: Client) -> None:
        assert AlbumChart.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert AlbumChart.de_list([], client) == []

    def test_de_json_all(self, client: Client, album_chart_item: AlbumChartItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'chartType': self.chart_type,
            'typeForFrom': self.type_for_from,
            'title': self.title,
            'description': self.description,
            'chartPositions': [album_chart_item.to_dict()],
            'backgroundImageUrl': self.background_image_url,
            'backgroundVideoUrl': self.background_video_url,
            'backgroundVideoId': self.background_video_id,
        }

        result = AlbumChart.de_json(json_dict, client)

        assert result is not None
        assert result.chart_type == self.chart_type
        assert result.type_for_from == self.type_for_from
        assert result.title == self.title
        assert result.description == self.description
        assert result.chart_positions == [album_chart_item]
        assert result.background_image_url == self.background_image_url
        assert result.background_video_url == self.background_video_url
        assert result.background_video_id == self.background_video_id

    def test_equality(self, album_chart_item: AlbumChartItem) -> None:
        a = AlbumChart(chart_type=self.chart_type, title=self.title, chart_positions=[album_chart_item])
        b = AlbumChart(chart_type=None, title=self.title, chart_positions=[album_chart_item])
        c = AlbumChart(chart_type=self.chart_type, title=self.title, chart_positions=[album_chart_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
