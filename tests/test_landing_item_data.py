from typing import Dict

from yandex_music import (
    Album,
    AlbumTrailerStatus,
    Artist,
    ChartPosition,
    Client,
    Cover,
    JSONType,
    LandingItemData,
    Playlist,
    SkeletonViewAllAction,
    Track,
)


class TestLandingItemData:
    id = 'fake-id'
    title = 'Тестовый заголовок'
    description = 'Тестовое описание'
    playlist_type = 'fake-playlist-type'
    likes_count = 21
    track_count = 21
    bookmate_option_required = True

    def test_expected_values(
        self,
        landing_item_data: LandingItemData,
        album: Album,
        album_trailer_status: AlbumTrailerStatus,
        artist: Artist,
        chart_position: ChartPosition,
        cover: Cover,
        playlist: Playlist,
        skeleton_view_all_action: SkeletonViewAllAction,
        track: Track,
    ) -> None:
        assert landing_item_data.id == self.id
        assert landing_item_data.title == self.title
        assert landing_item_data.description == self.description
        assert landing_item_data.playlist_type == self.playlist_type
        assert landing_item_data.album == album
        assert landing_item_data.artists == [artist]
        assert landing_item_data.artist == artist
        assert landing_item_data.playlist == playlist
        assert landing_item_data.track == track
        assert landing_item_data.chart == chart_position
        assert landing_item_data.likes_count == self.likes_count
        assert landing_item_data.track_count == self.track_count
        assert landing_item_data.bookmate_option_required is self.bookmate_option_required
        assert landing_item_data.trailer == album_trailer_status
        assert landing_item_data.action == skeleton_view_all_action
        assert landing_item_data.covers == [cover]

    def test_de_json_none(self, client: Client) -> None:
        assert LandingItemData.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert LandingItemData.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        album: Album,
        album_trailer_status: AlbumTrailerStatus,
        artist: Artist,
        chart_position: ChartPosition,
        cover: Cover,
        playlist: Playlist,
        skeleton_view_all_action: SkeletonViewAllAction,
        track: Track,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'playlistType': self.playlist_type,
            'album': album.to_dict(),
            'artists': [artist.to_dict()],
            'artist': artist.to_dict(),
            'playlist': playlist.to_dict(),
            'track': track.to_dict(),
            'chart': chart_position.to_dict(),
            'likesCount': self.likes_count,
            'trackCount': self.track_count,
            'bookmateOptionRequired': self.bookmate_option_required,
            'trailer': album_trailer_status.to_dict(),
            'action': skeleton_view_all_action.to_dict(),
            'covers': [cover.to_dict()],
        }

        result = LandingItemData.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.title == self.title
        assert result.description == self.description
        assert result.playlist_type == self.playlist_type
        assert result.album == album
        assert result.artists == [artist]
        assert result.artist == artist
        assert result.playlist == playlist
        assert result.track == track
        assert result.chart == chart_position
        assert result.likes_count == self.likes_count
        assert result.track_count == self.track_count
        assert result.bookmate_option_required is self.bookmate_option_required
        assert result.trailer == album_trailer_status
        assert result.action == skeleton_view_all_action
        assert result.covers == [cover]

    def test_equality(self, album: Album, artist: Artist, playlist: Playlist, track: Track) -> None:
        a = LandingItemData(id=self.id, title=self.title, album=album, artist=artist, playlist=playlist, track=track)
        b = LandingItemData(id=None, title=self.title, album=album, artist=artist, playlist=playlist, track=track)
        c = LandingItemData(id=self.id, title=self.title, album=album, artist=artist, playlist=playlist, track=track)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
