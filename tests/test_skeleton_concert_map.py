from typing import Dict

from yandex_music import Client, JSONType, SkeletonConcertMap


class TestSkeletonConcertMap:
    image_url = 'https://example.com/map.png'
    url = 'https://example.com/map'

    def test_expected_values(self, skeleton_concert_map: SkeletonConcertMap) -> None:
        assert skeleton_concert_map.image_url == self.image_url
        assert skeleton_concert_map.url == self.url

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonConcertMap.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'imageUrl': self.image_url,
            'url': self.url,
        }

        result = SkeletonConcertMap.de_json(json_dict, client)

        assert result is not None
        assert result.image_url == self.image_url
        assert result.url == self.url

    def test_equality(self) -> None:
        a = SkeletonConcertMap(image_url=self.image_url, url=self.url)
        b = SkeletonConcertMap(image_url='other', url=self.url)
        c = SkeletonConcertMap(image_url=self.image_url, url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
