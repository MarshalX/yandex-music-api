from typing import Dict

from yandex_music import Client, JSONType, RecapImage, RecapStatsItem


class TestRecapStatsItem:
    title = 'Тестовый заголовок'
    subtitle = 'Тестовый подзаголовок'

    def test_expected_values(self, recap_stats_item: RecapStatsItem, recap_image: RecapImage) -> None:
        assert recap_stats_item.title == self.title
        assert recap_stats_item.subtitle == self.subtitle
        assert recap_stats_item.image == recap_image

    def test_de_json_none(self, client: Client) -> None:
        assert RecapStatsItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapStatsItem.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_image: RecapImage) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'subtitle': self.subtitle,
            'image': recap_image.to_dict(),
        }

        result = RecapStatsItem.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.image == recap_image

    def test_equality(self) -> None:
        a = RecapStatsItem(title=self.title, subtitle=self.subtitle)
        b = RecapStatsItem(title=None, subtitle=self.subtitle)
        c = RecapStatsItem(title=self.title, subtitle=self.subtitle)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
