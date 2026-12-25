from typing import Dict

from yandex_music import Client, JSONType, SkeletonNewReleases, SkeletonRelease


class TestSkeletonNewReleases:
    def test_expected_values(
        self, skeleton_new_releases: SkeletonNewReleases, skeleton_release: SkeletonRelease
    ) -> None:
        assert skeleton_new_releases.new_releases == [skeleton_release]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonNewReleases.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_release: SkeletonRelease) -> None:
        json_dict: Dict[str, JSONType] = {
            'newReleases': [skeleton_release.to_dict()],
        }

        result = SkeletonNewReleases.de_json(json_dict, client)

        assert result is not None
        assert result.new_releases == [skeleton_release]

    def test_equality(self, skeleton_release: SkeletonRelease) -> None:
        a = SkeletonNewReleases(new_releases=[skeleton_release])
        b = SkeletonNewReleases(new_releases=[])
        c = SkeletonNewReleases(new_releases=[skeleton_release])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
