from typing import Dict

from yandex_music import Client, JSONType, RecapVideo


class TestRecapVideo:
    type = 'fake-type'
    from_ms = 17
    to_ms = 15
    position_ms = 21
    start_image_url = 'https://example.com/start_image_url'
    end_image_url = 'https://example.com/end_image_url'

    def test_expected_values(self, recap_video: RecapVideo) -> None:
        assert recap_video.type == self.type
        assert recap_video.from_ms == self.from_ms
        assert recap_video.to_ms == self.to_ms
        assert recap_video.position_ms == self.position_ms
        assert recap_video.start_image_url == self.start_image_url
        assert recap_video.end_image_url == self.end_image_url

    def test_de_json_none(self, client: Client) -> None:
        assert RecapVideo.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapVideo.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'fromMs': self.from_ms,
            'toMs': self.to_ms,
            'positionMs': self.position_ms,
            'startImageUrl': self.start_image_url,
            'endImageUrl': self.end_image_url,
        }

        result = RecapVideo.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.from_ms == self.from_ms
        assert result.to_ms == self.to_ms
        assert result.position_ms == self.position_ms
        assert result.start_image_url == self.start_image_url
        assert result.end_image_url == self.end_image_url

    def test_equality(self) -> None:
        a = RecapVideo(type=self.type, from_ms=self.from_ms, to_ms=self.to_ms, position_ms=self.position_ms)
        b = RecapVideo(type=None, from_ms=self.from_ms, to_ms=self.to_ms, position_ms=self.position_ms)
        c = RecapVideo(type=self.type, from_ms=self.from_ms, to_ms=self.to_ms, position_ms=self.position_ms)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
