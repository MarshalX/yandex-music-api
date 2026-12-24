from typing import Dict

from yandex_music import Client, JSONType, LandingItem, LandingItems, LandingItemsWeb, Pager


class TestLandingItems:
    title = 'Тестовый заголовок'

    def test_expected_values(
        self, landing_items: LandingItems, landing_item: LandingItem, landing_items_web: LandingItemsWeb, pager: Pager
    ) -> None:
        assert landing_items.title == self.title
        assert landing_items.items == [landing_item]
        assert landing_items.pager == pager
        assert landing_items.web == landing_items_web

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItems.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LandingItems.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, landing_item: LandingItem, landing_items_web: LandingItemsWeb, pager: Pager
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'items': [landing_item.to_dict()],
            'pager': pager.to_dict(),
            'web': landing_items_web.to_dict(),
        }

        result = LandingItems.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.items == [landing_item]
        assert result.pager == pager
        assert result.web == landing_items_web

    def test_equality(self, landing_item: LandingItem) -> None:
        a = LandingItems(title=self.title, items=[landing_item])
        b = LandingItems(title=None, items=[landing_item])
        c = LandingItems(title=self.title, items=[landing_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
