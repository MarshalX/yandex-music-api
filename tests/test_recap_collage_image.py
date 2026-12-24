from typing import Dict

from yandex_music import Client, JSONType, RecapCollageImage, RecapImage, RecapRectangle


class TestRecapCollageImage:
    def test_expected_values(
        self, recap_collage_image: RecapCollageImage, recap_image: RecapImage, recap_rectangle: RecapRectangle
    ) -> None:
        assert recap_collage_image.rectangle == recap_rectangle
        assert recap_collage_image.image == recap_image

    def test_de_json_none(self, client: Client) -> None:
        assert RecapCollageImage.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapCollageImage.de_list([], client) == []

    def test_de_json_all(self, client: Client, recap_image: RecapImage, recap_rectangle: RecapRectangle) -> None:
        json_dict: Dict[str, JSONType] = {
            'rectangle': recap_rectangle.to_dict(),
            'image': recap_image.to_dict(),
        }

        result = RecapCollageImage.de_json(json_dict, client)

        assert result is not None
        assert result.rectangle == recap_rectangle
        assert result.image == recap_image

    def test_equality(self, recap_image: RecapImage, recap_rectangle: RecapRectangle) -> None:
        a = RecapCollageImage(rectangle=recap_rectangle, image=recap_image)
        b = RecapCollageImage(rectangle=None, image=recap_image)
        c = RecapCollageImage(rectangle=recap_rectangle, image=recap_image)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
