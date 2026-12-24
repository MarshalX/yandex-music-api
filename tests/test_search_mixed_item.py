from typing import Dict

from yandex_music import (
    Album,
    Artist,
    ArtistInfo,
    Client,
    Clip,
    Concert,
    ConcertFeedItemData,
    JSONType,
    Playlist,
    SearchBestAlbum,
    SearchBestArtists,
    SearchBestOverview,
    SearchBestPlaylist,
    SearchBestReleases,
    SearchBestWave,
    SearchMixedItem,
    SearchWave,
    SimilarEntityData,
    Track,
    UpcomingAlbum,
)


class TestSearchMixedItem:
    type = 'track'

    def test_expected_values(
        self,
        search_mixed_item: SearchMixedItem,
        track: Track,
        album: Album,
        artist: Artist,
        playlist: Playlist,
        clip: Clip,
        concert_feed_item_data: ConcertFeedItemData,
        search_wave: SearchWave,
        similar_entity_data: SimilarEntityData,
        search_best_album: SearchBestAlbum,
        artist_info: ArtistInfo,
        search_best_artists: SearchBestArtists,
        search_best_playlist: SearchBestPlaylist,
        concert: Concert,
        upcoming_album: UpcomingAlbum,
        search_best_releases: SearchBestReleases,
        search_best_overview: SearchBestOverview,
        search_best_wave: SearchBestWave,
    ) -> None:
        assert search_mixed_item.type == self.type
        assert search_mixed_item.track == track
        assert search_mixed_item.album == album
        assert search_mixed_item.artist == artist
        assert search_mixed_item.playlist == playlist
        assert search_mixed_item.clip == clip
        assert search_mixed_item.podcast == album
        assert search_mixed_item.podcast_episode == track
        assert search_mixed_item.concert == concert_feed_item_data
        assert search_mixed_item.wave == search_wave
        assert search_mixed_item.q2v_wave == similar_entity_data
        assert search_mixed_item.best_result_track == track
        assert search_mixed_item.best_result_album == search_best_album
        assert search_mixed_item.best_result_recent_release == search_best_album
        assert search_mixed_item.best_result_artist == artist_info
        assert search_mixed_item.best_result_artists_related == search_best_artists
        assert search_mixed_item.best_result_playlist == search_best_playlist
        assert search_mixed_item.best_result_clip == clip
        assert search_mixed_item.best_result_concert == concert
        assert search_mixed_item.best_result_upcoming == upcoming_album
        assert search_mixed_item.best_result_releases == search_best_releases
        assert search_mixed_item.best_result_overview == search_best_overview
        assert search_mixed_item.best_result_wave == search_best_wave
        assert search_mixed_item.best_result_podcast == search_best_album
        assert search_mixed_item.best_result_podcast_episode == track
        assert search_mixed_item.best_result_book_chapter == track
        assert search_mixed_item.best_result_non_music == search_best_album

    def test_de_json_none(self, client: Client) -> None:
        assert SearchMixedItem.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert SearchMixedItem.de_list([], client) == []

    def test_de_json_all(
        self,
        client: Client,
        track: Track,
        album: Album,
        artist: Artist,
        playlist: Playlist,
        clip: Clip,
        concert_feed_item_data: ConcertFeedItemData,
        search_wave: SearchWave,
        similar_entity_data: SimilarEntityData,
        search_best_album: SearchBestAlbum,
        artist_info: ArtistInfo,
        search_best_artists: SearchBestArtists,
        search_best_playlist: SearchBestPlaylist,
        concert: Concert,
        upcoming_album: UpcomingAlbum,
        search_best_releases: SearchBestReleases,
        search_best_overview: SearchBestOverview,
        search_best_wave: SearchBestWave,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'type': self.type,
            'track': track.to_dict(),
            'album': album.to_dict(),
            'artist': artist.to_dict(),
            'playlist': playlist.to_dict(),
            'clip': clip.to_dict(),
            'podcast': album.to_dict(),
            'podcast_episode': track.to_dict(),
            'concert': concert_feed_item_data.to_dict(),
            'wave': search_wave.to_dict(),
            'q2v_wave': similar_entity_data.to_dict(),
            'best_result_track': track.to_dict(),
            'best_result_album': search_best_album.to_dict(),
            'best_result_recent_release': search_best_album.to_dict(),
            'best_result_artist': artist_info.to_dict(),
            'best_result_artists_related': search_best_artists.to_dict(),
            'best_result_playlist': search_best_playlist.to_dict(),
            'best_result_clip': clip.to_dict(),
            'best_result_concert': concert.to_dict(),
            'best_result_upcoming': upcoming_album.to_dict(),
            'best_result_releases': search_best_releases.to_dict(),
            'best_result_overview': search_best_overview.to_dict(),
            'best_result_wave': search_best_wave.to_dict(),
            'best_result_podcast': search_best_album.to_dict(),
            'best_result_podcast_episode': track.to_dict(),
            'best_result_book_chapter': track.to_dict(),
            'best_result_non_music': search_best_album.to_dict(),
        }

        result = SearchMixedItem.de_json(json_dict, client)

        assert result is not None
        assert result.type == self.type
        assert result.track == track
        assert result.album == album
        assert result.artist == artist
        assert result.playlist == playlist
        assert result.clip == clip
        assert result.podcast == album
        assert result.podcast_episode == track
        assert result.concert == concert_feed_item_data
        assert result.wave == search_wave
        assert result.q2v_wave == similar_entity_data
        assert result.best_result_track == track
        assert result.best_result_album == search_best_album
        assert result.best_result_recent_release == search_best_album
        assert result.best_result_artist == artist_info
        assert result.best_result_artists_related == search_best_artists
        assert result.best_result_playlist == search_best_playlist
        assert result.best_result_clip == clip
        assert result.best_result_concert == concert
        assert result.best_result_upcoming == upcoming_album
        assert result.best_result_releases == search_best_releases
        assert result.best_result_overview == search_best_overview
        assert result.best_result_wave == search_best_wave
        assert result.best_result_podcast == search_best_album
        assert result.best_result_podcast_episode == track
        assert result.best_result_book_chapter == track
        assert result.best_result_non_music == search_best_album

    def test_equality(self, track: Track, album: Album, artist: Artist, playlist: Playlist, clip: Clip) -> None:
        a = SearchMixedItem(
            type=self.type,
            track=track,
            album=album,
            artist=artist,
            playlist=playlist,
            clip=clip,
            podcast=album,
            podcast_episode=track,
        )
        b = SearchMixedItem(
            type='other',
            track=track,
            album=album,
            artist=artist,
            playlist=playlist,
            clip=clip,
            podcast=album,
            podcast_episode=track,
        )
        c = SearchMixedItem(
            type=self.type,
            track=track,
            album=album,
            artist=artist,
            playlist=playlist,
            clip=clip,
            podcast=album,
            podcast_episode=track,
        )

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
