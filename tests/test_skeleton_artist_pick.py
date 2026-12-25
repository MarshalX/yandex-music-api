from typing import Dict

from yandex_music import Artist, Client, JSONType, Playlist, SkeletonArtistPick


class TestSkeletonArtistPick:
    def test_expected_values(
        self, skeleton_artist_pick: SkeletonArtistPick, playlist: Playlist, artist: Artist
    ) -> None:
        assert skeleton_artist_pick.playlist == playlist
        assert skeleton_artist_pick.artists == [artist]

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonArtistPick.de_json({}, client) is None

    def test_de_json_all(self, client: Client, playlist: Playlist, artist: Artist) -> None:
        json_dict: Dict[str, JSONType] = {
            'playlist': playlist.to_dict(),
            'artists': [artist.to_dict()],
        }

        result = SkeletonArtistPick.de_json(json_dict, client)

        assert result is not None
        assert result.playlist == playlist
        assert result.artists == [artist]

    def test_equality(self, playlist: Playlist, artist: Artist) -> None:
        a = SkeletonArtistPick(playlist=playlist, artists=[artist])
        b = SkeletonArtistPick(playlist=None, artists=[artist])
        c = SkeletonArtistPick(playlist=playlist, artists=[artist])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
