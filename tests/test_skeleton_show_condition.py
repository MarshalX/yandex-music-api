from typing import Dict

from yandex_music import Client, JSONType, SkeletonShowCondition


class TestSkeletonShowCondition:
    condition = 'fake-condition'
    meta = 'fake-meta'

    def test_expected_values(self, skeleton_show_condition: SkeletonShowCondition) -> None:
        assert skeleton_show_condition.condition == self.condition
        assert skeleton_show_condition.meta == self.meta

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonShowCondition.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SkeletonShowCondition.de_list([], client) == []

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'condition': self.condition,
            'meta': self.meta,
        }

        result = SkeletonShowCondition.de_json(json_dict, client)

        assert result is not None
        assert result.condition == self.condition
        assert result.meta == self.meta

    def test_equality(self) -> None:
        a = SkeletonShowCondition(condition=self.condition, meta=self.meta)
        b = SkeletonShowCondition(condition=None, meta=self.meta)
        c = SkeletonShowCondition(condition=self.condition, meta=self.meta)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
