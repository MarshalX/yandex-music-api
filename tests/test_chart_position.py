from typing import Dict

from yandex_music import ChartPosition, Client, JSONType


class TestChartPosition:
    position = 3
    progress = 'same'
    shift = 1

    def test_expected_values(self, chart_position: ChartPosition) -> None:
        assert chart_position.position == self.position
        assert chart_position.progress == self.progress
        assert chart_position.shift == self.shift

    def test_de_json_none(self, client: Client) -> None:
        assert ChartPosition.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ChartPosition.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'position': self.position,
            'progress': self.progress,
            'shift': self.shift,
        }

        result = ChartPosition.de_json(json_dict, client)

        assert result is not None
        assert result.position == self.position
        assert result.progress == self.progress
        assert result.shift == self.shift

    def test_equality(self) -> None:
        a = ChartPosition(position=self.position, progress=self.progress)
        b = ChartPosition(position=None, progress=self.progress)
        c = ChartPosition(position=self.position, progress=self.progress)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
