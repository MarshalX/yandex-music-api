from typing import Dict

from yandex_music import ArtistLink, Client, JSONType, SkeletonArtistLink


class TestSkeletonArtistLink:
    def test_expected_values(self, skeleton_artist_link: SkeletonArtistLink, artist_link: ArtistLink) -> None:
        assert skeleton_artist_link.link == artist_link

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonArtistLink.de_json({}, client) is None

    def test_de_json_all(self, client: Client, artist_link: ArtistLink) -> None:
        json_dict: Dict[str, JSONType] = {
            'link': artist_link.to_dict(),
        }

        result = SkeletonArtistLink.de_json(json_dict, client)

        assert result is not None
        assert result.link == artist_link

    def test_equality(self, artist_link: ArtistLink) -> None:
        a = SkeletonArtistLink(link=artist_link)
        b = SkeletonArtistLink(link=None)
        c = SkeletonArtistLink(link=artist_link)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
