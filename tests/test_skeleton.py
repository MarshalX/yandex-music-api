from typing import Dict

from yandex_music import Client, JSONType, Skeleton, SkeletonBlock


class TestSkeleton:
    id = 'fake-id'
    title = 'Тестовый заголовок'

    def test_expected_values(self, skeleton: Skeleton, skeleton_block: SkeletonBlock) -> None:
        assert skeleton.id == self.id
        assert skeleton.title == self.title
        assert skeleton.blocks == [skeleton_block]

    def test_de_json_none(self, client: Client) -> None:
        assert Skeleton.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Skeleton.de_list([], client) == []

    def test_de_json_all(self, client: Client, skeleton_block: SkeletonBlock) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'blocks': [skeleton_block.to_dict()],
        }

        result = Skeleton.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.blocks == [skeleton_block]

    def test_equality(self) -> None:
        a = Skeleton(id=self.id, title=self.title)
        b = Skeleton(id=None, title=self.title)
        c = Skeleton(id=self.id, title=self.title)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
