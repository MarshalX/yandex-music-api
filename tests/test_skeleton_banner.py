from typing import Dict

from yandex_music import Client, JSONType, SkeletonBanner, SkeletonViewAllAction


class TestSkeletonBanner:
    id = 'fake-banner'
    text = 'Тестовый баннер'
    button_text = 'Открыть'

    def test_expected_values(
        self, skeleton_banner: SkeletonBanner, skeleton_view_all_action: SkeletonViewAllAction
    ) -> None:
        assert skeleton_banner.id == self.id
        assert skeleton_banner.text == self.text
        assert skeleton_banner.button_text == self.button_text
        assert skeleton_banner.action == skeleton_view_all_action

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonBanner.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'text': self.text,
            'buttonText': self.button_text,
            'action': skeleton_view_all_action.to_dict(),
        }

        result = SkeletonBanner.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.text == self.text
        assert result.button_text == self.button_text
        assert result.action == skeleton_view_all_action

    def test_equality(self) -> None:
        a = SkeletonBanner(id=self.id)
        b = SkeletonBanner(id='other')
        c = SkeletonBanner(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
