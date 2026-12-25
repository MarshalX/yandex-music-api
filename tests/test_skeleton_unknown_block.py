from typing import Dict

import pytest

from yandex_music import Client, JSONType, SkeletonUnknownBlock


class TestSkeletonUnknownBlock:
    data: Dict[str, JSONType] = {'fakeKind': [{'fakeValue': 1}]}

    def test_expected_values(self, skeleton_unknown_block: SkeletonUnknownBlock) -> None:
        assert skeleton_unknown_block.data == self.data

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonUnknownBlock.de_json({}, client) is None
        assert SkeletonUnknownBlock.de_json(None, client) is None

    def test_de_json_all(self, client: Client) -> None:
        result = SkeletonUnknownBlock.de_json(self.data, client)

        assert result is not None
        assert result.data == self.data

    def test_equality(self) -> None:
        a = SkeletonUnknownBlock(data='test')
        b = SkeletonUnknownBlock(data='other')
        c = SkeletonUnknownBlock(data='test')

        assert a != b
        assert hash(a) != hash(b)
        assert a == c

    @pytest.mark.parametrize(
        ('data', 'same', 'other'),
        [
            ({'a': 1, 'b': [{'c': None}]}, {'b': [{'c': None}], 'a': 1}, {'a': 1, 'b': [{'c': 2}]}),
            ([{'a': 1}, {'b': {'c': []}}], [{'a': 1}, {'b': {'c': []}}], [{'b': {'c': []}}, {'a': 1}]),
            ({'a': 1}, {'a': 1.0}, {'a': '1'}),
        ],
    )
    def test_equality_nested(self, data: JSONType, same: JSONType, other: JSONType) -> None:
        a = SkeletonUnknownBlock(data=data)
        b = SkeletonUnknownBlock(data=other)
        c = SkeletonUnknownBlock(data=same)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
        assert hash(a) == hash(c)
        assert len({a, b, c}) == 2
