from typing import Dict

from yandex_music import Client, Cover, JSONType, Playlist, SkeletonOpenPlaylist, SkeletonPlaylistSummary, Track


class TestSkeletonOpenPlaylist:
    def test_expected_values(
        self,
        skeleton_open_playlist: SkeletonOpenPlaylist,
        playlist: Playlist,
        track: Track,
        cover: Cover,
        skeleton_playlist_summary: SkeletonPlaylistSummary,
    ) -> None:
        assert skeleton_open_playlist.playlist == playlist
        assert skeleton_open_playlist.tracks == [track]
        assert skeleton_open_playlist.cover == cover
        assert skeleton_open_playlist.summary == skeleton_playlist_summary

    def test_de_json_none(self, client: Client) -> None:
        assert SkeletonOpenPlaylist.de_json({}, client) is None

    def test_de_json_all(
        self,
        client: Client,
        playlist: Playlist,
        track: Track,
        cover: Cover,
        skeleton_playlist_summary: SkeletonPlaylistSummary,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'playlist': playlist.to_dict(),
            'tracks': [track.to_dict()],
            'cover': cover.to_dict(),
            'summary': skeleton_playlist_summary.to_dict(),
        }

        result = SkeletonOpenPlaylist.de_json(json_dict, client)

        assert result is not None
        assert result.playlist == playlist
        assert result.tracks == [track]
        assert result.cover == cover
        assert result.summary == skeleton_playlist_summary

    def test_equality(self, playlist: Playlist, track: Track) -> None:
        a = SkeletonOpenPlaylist(playlist=playlist, tracks=[track])
        b = SkeletonOpenPlaylist(playlist=None, tracks=[track])
        c = SkeletonOpenPlaylist(playlist=playlist, tracks=[track])

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
