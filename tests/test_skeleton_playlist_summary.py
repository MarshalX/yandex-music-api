from typing import Dict

from yandex_music import Client, JSONType, SkeletonPlaylistSummary


class TestSkeletonPlaylistSummary:
    count = 42

    def test_expected_values(self, skeleton_playlist_summary: SkeletonPlaylistSummary) -> None:
        assert skeleton_playlist_summary.count == self.count

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonPlaylistSummary.de_json({}, client) is None

    def test_de_json_all(self, client: Client) -> None:
        json_dict: Dict[str, JSONType] = {
            'count': self.count,
        }

        result = SkeletonPlaylistSummary.de_json(json_dict, client)

        assert result is not None
        assert result.count == self.count

    def test_equality(self) -> None:
        a = SkeletonPlaylistSummary(count=self.count)
        b = SkeletonPlaylistSummary(count=0)
        c = SkeletonPlaylistSummary(count=self.count)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
