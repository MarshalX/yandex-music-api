from typing import Dict

from yandex_music import Client, JSONType, RecapImage


class TestRecapImage:
    type = 'SINGLE'
    cover = 'https://example.com/cover'
    cover_mask = 'https://example.com/cover_mask'
    cover_background = 'https://example.com/cover_background'
    shape = 'fake-shape'

    def test_expected_values(self, recap_image: RecapImage) -> None:
        assert recap_image.type == self.type
        assert recap_image.cover == self.cover
        assert recap_image.cover_mask == self.cover_mask
        assert recap_image.cover_background == self.cover_background
        assert recap_image.shape == self.shape

    def test_de_json_none(self, client: Client) -> None:
        assert RecapImage.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapImage.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'cover': self.cover,
            'coverMask': self.cover_mask,
            'coverBackground': self.cover_background,
            'shape': self.shape,
        }

        result = RecapImage.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.cover == self.cover
        assert result.cover_mask == self.cover_mask
        assert result.cover_background == self.cover_background
        assert result.shape == self.shape

    def test_equality(self) -> None:
        a = RecapImage(type=self.type, cover=self.cover)
        b = RecapImage(type=None, cover=self.cover)
        c = RecapImage(type=self.type, cover=self.cover)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
