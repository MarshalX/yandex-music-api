from typing import Dict

from yandex_music import Client, JSONType, SkeletonInStyle, SkeletonInStyleTab


class TestSkeletonInStyle:
    def test_expected_values(
        self, skeleton_in_style: SkeletonInStyle, skeleton_in_style_tab: SkeletonInStyleTab
    ) -> None:
        assert skeleton_in_style.in_style_tabs == [skeleton_in_style_tab]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonInStyle.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_in_style_tab: SkeletonInStyleTab) -> None:
        json_dict: Dict[str, JSONType] = {
            'inStyleTabs': [skeleton_in_style_tab.to_dict()],
        }

        result = SkeletonInStyle.de_json(json_dict, client)

        assert result is not None
        assert result.in_style_tabs == [skeleton_in_style_tab]

    def test_equality(self, skeleton_in_style_tab: SkeletonInStyleTab) -> None:
        a = SkeletonInStyle(in_style_tabs=[skeleton_in_style_tab])
        b = SkeletonInStyle(in_style_tabs=[])
        c = SkeletonInStyle(in_style_tabs=[skeleton_in_style_tab])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
