from typing import Dict

from yandex_music import Client, Cover, JSONType, SkeletonInStyleTab, SkeletonRelease


class TestSkeletonInStyleTab:
    id = 12345
    title = 'Тестовая вкладка'

    def test_expected_values(
        self, skeleton_in_style_tab: SkeletonInStyleTab, cover: Cover, skeleton_release: SkeletonRelease
    ) -> None:
        assert skeleton_in_style_tab.id == self.id
        assert skeleton_in_style_tab.title == self.title
        assert skeleton_in_style_tab.cover == cover
        assert skeleton_in_style_tab.items == [skeleton_release]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonInStyleTab.de_json({}, client) is None

    def test_de_json_all(self, client: Client, cover: Cover, skeleton_release: SkeletonRelease) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'cover': cover.to_dict(),
            'items': [skeleton_release.to_dict()],
        }

        result = SkeletonInStyleTab.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.cover == cover
        assert result.items == [skeleton_release]

    def test_equality(self, skeleton_release: SkeletonRelease) -> None:
        a = SkeletonInStyleTab(id=self.id, title=self.title, items=[skeleton_release])
        b = SkeletonInStyleTab(id=0, title=self.title, items=[skeleton_release])
        c = SkeletonInStyleTab(id=self.id, title=self.title, items=[skeleton_release])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
