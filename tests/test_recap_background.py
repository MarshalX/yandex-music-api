from typing import Dict

from yandex_music import Client, JSONType, RecapBackground


class TestRecapBackground:
    bg_image_url = 'https://example.com/bg_image_url'
    video_url = 'https://example.com/video_url'
    video_id = 'fake-video-id'
    first_frame_thumb_hash = 'fake-first-frame-thumb-hash'
    first_frame_video_url = 'https://example.com/first_frame_video_url'
    last_frame_video_url = 'https://example.com/last_frame_video_url'
    with_sound = True
    with_personal_color = True
    video_loop_enabled = True

    def test_expected_values(self, recap_background: RecapBackground) -> None:
        assert recap_background.bg_image_url == self.bg_image_url
        assert recap_background.video_url == self.video_url
        assert recap_background.video_id == self.video_id
        assert recap_background.first_frame_thumb_hash == self.first_frame_thumb_hash
        assert recap_background.first_frame_video_url == self.first_frame_video_url
        assert recap_background.last_frame_video_url == self.last_frame_video_url
        assert recap_background.with_sound is self.with_sound
        assert recap_background.with_personal_color is self.with_personal_color
        assert recap_background.video_loop_enabled is self.video_loop_enabled

    def test_de_json_none(self, client: Client) -> None:
        assert RecapBackground.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert RecapBackground.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'bgImageUrl': self.bg_image_url,
            'videoUrl': self.video_url,
            'videoId': self.video_id,
            'firstFrameThumbHash': self.first_frame_thumb_hash,
            'firstFrameVideoUrl': self.first_frame_video_url,
            'lastFrameVideoUrl': self.last_frame_video_url,
            'withSound': self.with_sound,
            'withPersonalColor': self.with_personal_color,
            'videoLoopEnabled': self.video_loop_enabled,
        }

        result = RecapBackground.de_json(json_dict, client)

        assert result is not None
        assert result.bg_image_url == self.bg_image_url
        assert result.video_url == self.video_url
        assert result.video_id == self.video_id
        assert result.first_frame_thumb_hash == self.first_frame_thumb_hash
        assert result.first_frame_video_url == self.first_frame_video_url
        assert result.last_frame_video_url == self.last_frame_video_url
        assert result.with_sound is self.with_sound
        assert result.with_personal_color is self.with_personal_color
        assert result.video_loop_enabled is self.video_loop_enabled

    def test_equality(self) -> None:
        a = RecapBackground(bg_image_url=self.bg_image_url, video_url=self.video_url)
        b = RecapBackground(bg_image_url=None, video_url=self.video_url)
        c = RecapBackground(bg_image_url=self.bg_image_url, video_url=self.video_url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
