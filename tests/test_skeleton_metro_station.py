from typing import Dict

from yandex_music import Client, JSONType, SkeletonMetroStation


class TestSkeletonMetroStation:
    title = 'Тестовая станция'
    line_color = '#112233'

    def test_expected_values(self, skeleton_metro_station: SkeletonMetroStation) -> None:
        assert skeleton_metro_station.title == self.title
        assert skeleton_metro_station.line_color == self.line_color

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonMetroStation.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'lineColor': self.line_color,
        }

        result = SkeletonMetroStation.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.line_color == self.line_color

    def test_equality(self) -> None:
        a = SkeletonMetroStation(title=self.title, line_color=self.line_color)
        b = SkeletonMetroStation(title='other', line_color=self.line_color)
        c = SkeletonMetroStation(title=self.title, line_color=self.line_color)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
