from typing import Dict

from yandex_music import Client, JSONType, Playlist, PlaylistAvailability, SearchBestPlaylist


class TestSearchBestPlaylist:
    generated_playlist_type = 'playlistOfTheDay'
    likes_count = 100
    track_count = 60
    child_content = False

    def test_expected_values(
        self, search_best_playlist: SearchBestPlaylist, playlist: Playlist, playlist_availability: PlaylistAvailability
    ) -> None:
        assert search_best_playlist.playlist == playlist
        assert search_best_playlist.generated_playlist_type == self.generated_playlist_type
        assert search_best_playlist.likes_count == self.likes_count
        assert search_best_playlist.track_count == self.track_count
        assert search_best_playlist.trailer == playlist_availability
        assert search_best_playlist.child_content is self.child_content

    def test_de_json_none(self, client: Client) -> None:
        assert SearchBestPlaylist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchBestPlaylist.de_list([], client) == []

    def test_de_json_all(self, client: Client, playlist: Playlist, playlist_availability: PlaylistAvailability) -> None:
        json_dict: Dict[str, JSONType] = {
            'playlist': playlist.to_dict(),
            'generatedPlaylistType': self.generated_playlist_type,
            'likesCount': self.likes_count,
            'trackCount': self.track_count,
            'trailer': playlist_availability.to_dict(),
            'childContent': self.child_content,
        }

        result = SearchBestPlaylist.de_json(json_dict, client)

        assert result is not None
        assert result.playlist == playlist
        assert result.generated_playlist_type == self.generated_playlist_type
        assert result.likes_count == self.likes_count
        assert result.track_count == self.track_count
        assert result.trailer == playlist_availability
        assert result.child_content is self.child_content

    def test_equality(self, playlist: Playlist, playlist_availability: PlaylistAvailability) -> None:
        a = SearchBestPlaylist(
            playlist=playlist,
            generated_playlist_type=self.generated_playlist_type,
            likes_count=self.likes_count,
            track_count=self.track_count,
            trailer=playlist_availability,
            child_content=self.child_content,
        )
        b = SearchBestPlaylist(
            playlist=None,
            generated_playlist_type=self.generated_playlist_type,
            likes_count=self.likes_count,
            track_count=self.track_count,
            trailer=playlist_availability,
            child_content=self.child_content,
        )
        c = SearchBestPlaylist(
            playlist=playlist,
            generated_playlist_type=self.generated_playlist_type,
            likes_count=self.likes_count,
            track_count=self.track_count,
            trailer=playlist_availability,
            child_content=self.child_content,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
