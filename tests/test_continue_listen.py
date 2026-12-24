from typing import Dict

from yandex_music import Client, ContinueListen, ContinueListenItem, ContinueListenShelf, JSONType


class TestContinueListen:
    def test_expected_values(
        self,
        continue_listen: ContinueListen,
        continue_listen_item: ContinueListenItem,
        continue_listen_shelf: ContinueListenShelf,
    ) -> None:
        assert continue_listen.bookshelf == continue_listen_shelf
        assert continue_listen.new_episodes == continue_listen_shelf
        assert continue_listen.last_played == continue_listen_item

    def test_de_json_none(self, client: Client) -> None:
        assert ContinueListen.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ContinueListen.de_list([], client) == []

    def test_de_json_all(
        self, client: Client, continue_listen_item: ContinueListenItem, continue_listen_shelf: ContinueListenShelf
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'bookshelf': continue_listen_shelf.to_dict(),
            'newEpisodes': continue_listen_shelf.to_dict(),
            'lastPlayed': continue_listen_item.to_dict(),
        }

        result = ContinueListen.de_json(json_dict, client)

        assert result is not None
        assert result.bookshelf == continue_listen_shelf
        assert result.new_episodes == continue_listen_shelf
        assert result.last_played == continue_listen_item

    def test_equality(
        self, continue_listen_item: ContinueListenItem, continue_listen_shelf: ContinueListenShelf
    ) -> None:
        a = ContinueListen(
            bookshelf=continue_listen_shelf, new_episodes=continue_listen_shelf, last_played=continue_listen_item
        )
        b = ContinueListen(bookshelf=None, new_episodes=continue_listen_shelf, last_played=continue_listen_item)
        c = ContinueListen(
            bookshelf=continue_listen_shelf, new_episodes=continue_listen_shelf, last_played=continue_listen_item
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
