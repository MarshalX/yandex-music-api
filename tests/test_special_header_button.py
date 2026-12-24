from typing import Dict

from yandex_music import Client, JSONType, SkeletonViewAllAction, SpecialHeaderButton


class TestSpecialHeaderButton:
    title = 'Тестовый заголовок'

    def test_expected_values(
        self, special_header_button: SpecialHeaderButton, skeleton_view_all_action: SkeletonViewAllAction
    ) -> None:
        assert special_header_button.title == self.title
        assert special_header_button.action == skeleton_view_all_action

    def test_de_json_none(self, client: Client) -> None:
        assert SpecialHeaderButton.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SpecialHeaderButton.de_list([], client) == []

    def test_de_json_all(self, client: Client, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'action': skeleton_view_all_action.to_dict(),
        }

        result = SpecialHeaderButton.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.action == skeleton_view_all_action

    def test_equality(self, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        a = SpecialHeaderButton(title=self.title, action=skeleton_view_all_action)
        b = SpecialHeaderButton(title=None, action=skeleton_view_all_action)
        c = SpecialHeaderButton(title=self.title, action=skeleton_view_all_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
