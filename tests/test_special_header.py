from typing import Dict

from yandex_music import Client, JSONType, SpecialHeader, SpecialHeaderButton, SpecialHeaderDoodle, SpecialHeaderTheme


class TestSpecialHeader:
    title = 'Тестовый заголовок'

    def test_expected_values(
        self,
        special_header: SpecialHeader,
        special_header_button: SpecialHeaderButton,
        special_header_doodle: SpecialHeaderDoodle,
        special_header_theme: SpecialHeaderTheme,
    ) -> None:
        assert special_header.title == self.title
        assert special_header.light_theme == special_header_theme
        assert special_header.dark_theme == special_header_theme
        assert special_header.button == special_header_button
        assert special_header.doodle == special_header_doodle

    def test_de_json_none(self, client: Client) -> None:
        assert SpecialHeader.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SpecialHeader.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        special_header_button: SpecialHeaderButton,
        special_header_doodle: SpecialHeaderDoodle,
        special_header_theme: SpecialHeaderTheme,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'lightTheme': special_header_theme.to_dict(),
            'darkTheme': special_header_theme.to_dict(),
            'button': special_header_button.to_dict(),
            'doodle': special_header_doodle.to_dict(),
        }

        result = SpecialHeader.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.light_theme == special_header_theme
        assert result.dark_theme == special_header_theme
        assert result.button == special_header_button
        assert result.doodle == special_header_doodle

    def test_equality(self, special_header_button: SpecialHeaderButton) -> None:
        a = SpecialHeader(title=self.title, button=special_header_button)
        b = SpecialHeader(title=None, button=special_header_button)
        c = SpecialHeader(title=self.title, button=special_header_button)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
