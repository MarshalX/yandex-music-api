from typing import Dict

from yandex_music import Client, JSONType, MainPageAnimation, MainPageCover, MainPageImage


class TestMainPageCover:
    def test_expected_values(
        self, main_page_cover: MainPageCover, main_page_image: MainPageImage, main_page_animation: MainPageAnimation
    ) -> None:
        assert main_page_cover.image == main_page_image
        assert main_page_cover.animation == main_page_animation

    def test_de_json_none(self, client: Client) -> None:
        assert MainPageCover.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert MainPageCover.de_list([], client) == []

    def test_de_json_required(self, client: Client, main_page_image: MainPageImage) -> None:
        json_dict: Dict[str, JSONType] = {'image': main_page_image.to_dict()}

        result = MainPageCover.de_json(json_dict, client)

        assert result is not None
        assert result.image == main_page_image

    def test_de_json_all(
        self, client: Client, main_page_image: MainPageImage, main_page_animation: MainPageAnimation
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'image': main_page_image.to_dict(),
            'animation': main_page_animation.to_dict(),
        }

        result = MainPageCover.de_json(json_dict, client)

        assert result is not None
        assert result.image == main_page_image
        assert result.animation == main_page_animation

    def test_equality(self, main_page_image: MainPageImage, main_page_animation: MainPageAnimation) -> None:
        a = MainPageCover(image=main_page_image, animation=main_page_animation)
        b = MainPageCover(image=None, animation=main_page_animation)
        c = MainPageCover(image=main_page_image, animation=main_page_animation)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
