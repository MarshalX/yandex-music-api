from typing import Dict

from yandex_music import Client, JSONType, RecapButtonData, SkeletonViewAllAction


class TestRecapButtonData:
    title = 'Тестовый заголовок'
    message = 'Тестовый текст'
    bg_color = '#a1b2c3'
    title_color = '#a1b2c3'
    button_color = '#a1b2c3'
    text_color = '#a1b2c3'
    image_url = 'https://example.com/image_url'

    def test_expected_values(
        self, recap_button_data: RecapButtonData, skeleton_view_all_action: SkeletonViewAllAction
    ) -> None:
        assert recap_button_data.title == self.title
        assert recap_button_data.message == self.message
        assert recap_button_data.action == skeleton_view_all_action
        assert recap_button_data.bg_color == self.bg_color
        assert recap_button_data.title_color == self.title_color
        assert recap_button_data.button_color == self.button_color
        assert recap_button_data.text_color == self.text_color
        assert recap_button_data.image_url == self.image_url

    def test_de_json_none(self, client: Client) -> None:
        assert RecapButtonData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapButtonData.de_list([], client) == []

    def test_de_json_all(self, client: Client, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'message': self.message,
            'action': skeleton_view_all_action.to_dict(),
            'bgColor': self.bg_color,
            'titleColor': self.title_color,
            'buttonColor': self.button_color,
            'textColor': self.text_color,
            'imageUrl': self.image_url,
        }

        result = RecapButtonData.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.message == self.message
        assert result.action == skeleton_view_all_action
        assert result.bg_color == self.bg_color
        assert result.title_color == self.title_color
        assert result.button_color == self.button_color
        assert result.text_color == self.text_color
        assert result.image_url == self.image_url

    def test_equality(self, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        a = RecapButtonData(title=self.title, action=skeleton_view_all_action)
        b = RecapButtonData(title=None, action=skeleton_view_all_action)
        c = RecapButtonData(title=self.title, action=skeleton_view_all_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
