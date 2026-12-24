from typing import Dict

from yandex_music import Client, JSONType, SkeletonViewAllAction, SpecialHeaderDoodle


class TestSpecialHeaderDoodle:
    def test_expected_values(
        self, special_header_doodle: SpecialHeaderDoodle, skeleton_view_all_action: SkeletonViewAllAction
    ) -> None:
        assert special_header_doodle.action == skeleton_view_all_action

    def test_de_json_none(self, client: Client) -> None:
        assert SpecialHeaderDoodle.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SpecialHeaderDoodle.de_list([], client) == []

    def test_de_json_all(self, client: Client, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'action': skeleton_view_all_action.to_dict(),
        }

        result = SpecialHeaderDoodle.de_json(json_dict, client)

        assert result is not None
        assert result.action == skeleton_view_all_action

    def test_equality(self, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        a = SpecialHeaderDoodle(action=skeleton_view_all_action)
        b = SpecialHeaderDoodle(action=None)
        c = SpecialHeaderDoodle(action=skeleton_view_all_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
