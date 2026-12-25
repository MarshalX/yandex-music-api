from typing import Dict

from yandex_music import Client, JSONType, SkeletonSpecial, SkeletonSpecialTheme, SkeletonViewAllAction


class TestSkeletonSpecial:
    id = 'fake-special'
    title = 'Тестовый блок'
    subtitle = 'Тестовое описание'
    button_title = 'Открыть'
    image_url = 'example.com/special/%%'
    align = 'left'
    adv_disclaimer = 'Тестовый дисклеймер'

    def test_expected_values(
        self,
        skeleton_special: SkeletonSpecial,
        skeleton_view_all_action: SkeletonViewAllAction,
        skeleton_special_theme: SkeletonSpecialTheme,
    ) -> None:
        assert skeleton_special.id == self.id
        assert skeleton_special.title == self.title
        assert skeleton_special.subtitle == self.subtitle
        assert skeleton_special.button_title == self.button_title
        assert skeleton_special.image_url == self.image_url
        assert skeleton_special.align == self.align
        assert skeleton_special.adv_disclaimer == self.adv_disclaimer
        assert skeleton_special.action == skeleton_view_all_action
        assert skeleton_special.light_theme == skeleton_special_theme
        assert skeleton_special.dark_theme == skeleton_special_theme

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonSpecial.de_json({}, client) is None

    def test_de_json_all(
        self,
        client: Client,
        skeleton_view_all_action: SkeletonViewAllAction,
        skeleton_special_theme: SkeletonSpecialTheme,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'subtitle': self.subtitle,
            'buttonTitle': self.button_title,
            'imageUrl': self.image_url,
            'align': self.align,
            'advDisclaimer': self.adv_disclaimer,
            'action': skeleton_view_all_action.to_dict(),
            'lightTheme': skeleton_special_theme.to_dict(),
            'darkTheme': skeleton_special_theme.to_dict(),
        }

        result = SkeletonSpecial.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.subtitle == self.subtitle
        assert result.button_title == self.button_title
        assert result.image_url == self.image_url
        assert result.align == self.align
        assert result.adv_disclaimer == self.adv_disclaimer
        assert result.action == skeleton_view_all_action
        assert result.light_theme == skeleton_special_theme
        assert result.dark_theme == skeleton_special_theme

    def test_equality(self) -> None:
        a = SkeletonSpecial(id=self.id)
        b = SkeletonSpecial(id='other')
        c = SkeletonSpecial(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
