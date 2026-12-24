from typing import Dict

from yandex_music import Client, JSONType, RadioRegion


class TestRadioRegion:
    slug = 'test-region'
    name = 'Тестовый регион'
    comment = 'Тестовый поток'
    is_pinned = True

    def test_expected_values(self, radio_region: RadioRegion) -> None:
        assert radio_region.slug == self.slug
        assert radio_region.name == self.name
        assert radio_region.comment == self.comment
        assert radio_region.is_pinned is self.is_pinned

    def test_de_json_none(self, client: Client) -> None:
        assert RadioRegion.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RadioRegion.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'slug': self.slug,
            'name': self.name,
            'comment': self.comment,
            'isPinned': self.is_pinned,
        }

        result = RadioRegion.de_json(json_dict, client)

        assert result is not None
        assert result.slug == self.slug
        assert result.name == self.name
        assert result.comment == self.comment
        assert result.is_pinned is self.is_pinned

    def test_equality(self) -> None:
        a = RadioRegion(slug=self.slug)
        b = RadioRegion(slug='other')
        c = RadioRegion(slug=self.slug)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
