from typing import Dict

from yandex_music import Client, JSONType, SkeletonContentTab, SkeletonContentTabs


class TestSkeletonContentTabs:
    def test_expected_values(
        self, skeleton_content_tabs: SkeletonContentTabs, skeleton_content_tab: SkeletonContentTab
    ) -> None:
        assert skeleton_content_tabs.tabs == [skeleton_content_tab]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonContentTabs.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_content_tab: SkeletonContentTab) -> None:
        json_dict: Dict[str, JSONType] = {
            'tabs': [skeleton_content_tab.to_dict()],
        }

        result = SkeletonContentTabs.de_json(json_dict, client)

        assert result is not None
        assert result.tabs == [skeleton_content_tab]

    def test_equality(self, skeleton_content_tab: SkeletonContentTab) -> None:
        a = SkeletonContentTabs(tabs=[skeleton_content_tab])
        b = SkeletonContentTabs(tabs=[])
        c = SkeletonContentTabs(tabs=[skeleton_content_tab])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
