from typing import Dict

from yandex_music import Client, JSONType, LandingItem, SkeletonContentTab


class TestSkeletonContentTab:
    id = 'fake-tab'
    type = 'album_tab'
    title = 'Тестовая вкладка'
    subtitle = 'Тестовый подзаголовок'
    covers = ['example.com/cover/%%']

    def test_expected_values(self, skeleton_content_tab: SkeletonContentTab, landing_item: LandingItem) -> None:
        assert skeleton_content_tab.id == self.id
        assert skeleton_content_tab.type == self.type
        assert skeleton_content_tab.title == self.title
        assert skeleton_content_tab.subtitle == self.subtitle
        assert skeleton_content_tab.covers == self.covers
        assert skeleton_content_tab.items == [landing_item]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonContentTab.de_json({}, client) is None

    def test_de_json_all(self, client: Client, landing_item: LandingItem) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'type': self.type,
            'title': self.title,
            'subtitle': self.subtitle,
            'covers': self.covers,
            'items': [landing_item.to_dict()],
        }

        result = SkeletonContentTab.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.type == self.type
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.covers == self.covers
        assert result.items == [landing_item]

    def test_equality(self, landing_item: LandingItem) -> None:
        a = SkeletonContentTab(id=self.id, type=self.type, title=self.title, items=[landing_item])
        b = SkeletonContentTab(id='other', type=self.type, title=self.title, items=[landing_item])
        c = SkeletonContentTab(id=self.id, type=self.type, title=self.title, items=[landing_item])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
