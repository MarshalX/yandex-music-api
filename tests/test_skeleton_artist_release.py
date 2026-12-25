from typing import Dict

from yandex_music import Client, JSONType, SkeletonArtistRelease, SkeletonRelease


class TestSkeletonArtistRelease:
    presaved = True

    def test_expected_values(
        self, skeleton_artist_release: SkeletonArtistRelease, skeleton_release: SkeletonRelease
    ) -> None:
        assert skeleton_artist_release.release == skeleton_release
        assert skeleton_artist_release.presaved is self.presaved

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonArtistRelease.de_json({}, client) is None

    def test_de_json_all(self, client: Client, skeleton_release: SkeletonRelease) -> None:
        json_dict: Dict[str, JSONType] = {
            'release': skeleton_release.to_dict(),
            'presaved': self.presaved,
        }

        result = SkeletonArtistRelease.de_json(json_dict, client)

        assert result is not None
        assert result.release == skeleton_release
        assert result.presaved is self.presaved

    def test_equality(self, skeleton_release: SkeletonRelease) -> None:
        a = SkeletonArtistRelease(release=skeleton_release, presaved=self.presaved)
        b = SkeletonArtistRelease(release=skeleton_release, presaved=not self.presaved)
        c = SkeletonArtistRelease(release=skeleton_release, presaved=self.presaved)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
