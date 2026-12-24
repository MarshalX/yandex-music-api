from typing import Dict

from yandex_music import Client, JSONType, NewEpisodes, NewEpisodesBlock


class TestNewEpisodes:
    title = 'Тестовый заголовок'

    def test_expected_values(self, new_episodes: NewEpisodes, new_episodes_block: NewEpisodesBlock) -> None:
        assert new_episodes.title == self.title
        assert new_episodes.blocks == [new_episodes_block]

    def test_de_json_none(self, client: Client) -> None:
        assert NewEpisodes.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert NewEpisodes.de_list([], client) == []

    def test_de_json_all(self, client: Client, new_episodes_block: NewEpisodesBlock) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'blocks': [new_episodes_block.to_dict()],
        }

        result = NewEpisodes.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.blocks == [new_episodes_block]

    def test_equality(self, new_episodes_block: NewEpisodesBlock) -> None:
        a = NewEpisodes(title=self.title, blocks=[new_episodes_block])
        b = NewEpisodes(title=None, blocks=[new_episodes_block])
        c = NewEpisodes(title=self.title, blocks=[new_episodes_block])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
