from typing import Dict

from yandex_music import Client, ContinueListenShelf, Cover, JSONType, SkeletonViewAllAction


class TestContinueListenShelf:
    title = 'Тестовый заголовок'
    book_count = 20
    podcast_count = 23
    track_count = 21

    def test_expected_values(
        self, continue_listen_shelf: ContinueListenShelf, cover: Cover, skeleton_view_all_action: SkeletonViewAllAction
    ) -> None:
        assert continue_listen_shelf.title == self.title
        assert continue_listen_shelf.book_count == self.book_count
        assert continue_listen_shelf.podcast_count == self.podcast_count
        assert continue_listen_shelf.track_count == self.track_count
        assert continue_listen_shelf.covers == [cover]
        assert continue_listen_shelf.action == skeleton_view_all_action

    def test_de_json_none(self, client: Client) -> None:
        assert ContinueListenShelf.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert ContinueListenShelf.de_list([], client) == []

    def test_de_json_all(self, client: Client, cover: Cover, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        json_dict: Dict[str, JSONType] = {
            'title': self.title,
            'bookCount': self.book_count,
            'podcastCount': self.podcast_count,
            'trackCount': self.track_count,
            'covers': [cover.to_dict()],
            'action': skeleton_view_all_action.to_dict(),
        }

        result = ContinueListenShelf.de_json(json_dict, client)

        assert result is not None
        assert result.title == self.title
        assert result.book_count == self.book_count
        assert result.podcast_count == self.podcast_count
        assert result.track_count == self.track_count
        assert result.covers == [cover]
        assert result.action == skeleton_view_all_action

    def test_equality(self, skeleton_view_all_action: SkeletonViewAllAction) -> None:
        a = ContinueListenShelf(title=self.title, action=skeleton_view_all_action)
        b = ContinueListenShelf(title=None, action=skeleton_view_all_action)
        c = ContinueListenShelf(title=self.title, action=skeleton_view_all_action)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
