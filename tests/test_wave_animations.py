from typing import Dict

from yandex_music import Client, JSONType, WaveAnimations


class TestWaveAnimations:
    collection_animation = 'https://example.com/collection'
    personal_playlists_animation = 'https://example.com/playlists'
    personal_background_image_url = 'example.com/background/%%'
    square_agent_animation = 'https://example.com/square'
    circle_agent_animation = 'https://example.com/circle'

    def test_expected_values(self, wave_animations: WaveAnimations) -> None:
        assert wave_animations.collection_animation == self.collection_animation
        assert wave_animations.personal_playlists_animation == self.personal_playlists_animation
        assert wave_animations.personal_background_image_url == self.personal_background_image_url
        assert wave_animations.square_agent_animation == self.square_agent_animation
        assert wave_animations.circle_agent_animation == self.circle_agent_animation

    def test_de_json_none(self, client: Client) -> None:
        assert WaveAnimations.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert WaveAnimations.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'collectionAnimation': self.collection_animation,
            'personalPlaylistsAnimation': self.personal_playlists_animation,
            'personalBackgroundImageUrl': self.personal_background_image_url,
            'squareAgentAnimation': self.square_agent_animation,
            'circleAgentAnimation': self.circle_agent_animation,
        }

        result = WaveAnimations.de_json(json_dict, client)

        assert result is not None
        assert result.collection_animation == self.collection_animation
        assert result.personal_playlists_animation == self.personal_playlists_animation
        assert result.personal_background_image_url == self.personal_background_image_url
        assert result.square_agent_animation == self.square_agent_animation
        assert result.circle_agent_animation == self.circle_agent_animation

    def test_equality(self) -> None:
        a = WaveAnimations(
            collection_animation=self.collection_animation,
            personal_playlists_animation=self.personal_playlists_animation,
            personal_background_image_url=self.personal_background_image_url,
            square_agent_animation=self.square_agent_animation,
            circle_agent_animation=self.circle_agent_animation,
        )
        b = WaveAnimations(
            collection_animation='other',
            personal_playlists_animation=self.personal_playlists_animation,
            personal_background_image_url=self.personal_background_image_url,
            square_agent_animation=self.square_agent_animation,
            circle_agent_animation=self.circle_agent_animation,
        )
        c = WaveAnimations(
            collection_animation=self.collection_animation,
            personal_playlists_animation=self.personal_playlists_animation,
            personal_background_image_url=self.personal_background_image_url,
            square_agent_animation=self.square_agent_animation,
            circle_agent_animation=self.circle_agent_animation,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
