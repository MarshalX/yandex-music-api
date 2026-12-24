from typing import Dict

from yandex_music import Client, JSONType, MainPageAnimation


class TestMainPageAnimation:
    url = 'https://example.com/animation'
    repeat_mode = 'loop'
    launch_policy = 'once_per_session'

    def test_expected_values(self, main_page_animation: MainPageAnimation) -> None:
        assert main_page_animation.url == self.url
        assert main_page_animation.repeat_mode == self.repeat_mode
        assert main_page_animation.launch_policy == self.launch_policy

    def test_de_json_none(self, client: Client) -> None:
        assert MainPageAnimation.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert MainPageAnimation.de_list([], client) == []

    def test_de_json_required(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {'url': self.url}

        result = MainPageAnimation.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'url': self.url,
            'repeatMode': self.repeat_mode,
            'launchPolicy': self.launch_policy,
        }

        result = MainPageAnimation.de_json(json_dict, client)

        assert result is not None
        assert result.url == self.url
        assert result.repeat_mode == self.repeat_mode
        assert result.launch_policy == self.launch_policy

    def test_equality(self) -> None:
        a = MainPageAnimation(url=self.url)
        b = MainPageAnimation(url='other')
        c = MainPageAnimation(url=self.url)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
