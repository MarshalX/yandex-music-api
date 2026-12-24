from typing import Dict

from yandex_music import Album, Artist, Client, Cover, Fade, JSONType, TrackV2


class TestTrackV2:
    id = '12345'
    real_id = '12345'
    title = 'Выдуманный трек'
    version_title = 'Remix'
    type = 'music'
    playable = True
    duration_ms = 180000
    lyrics_availability = 'SYNC'
    available_for_options = ['bookmate']
    disclaimers = ['modal']
    child_content = False
    remember_position = False
    has_trailer = True
    track_source = 'OWN'
    pub_date = '2024-01-01T12:00:00.000Z'
    background_video_id = 'video-1'
    ugc_artist_name = 'Выдуманный артист'

    def test_expected_values(self, track_v2: TrackV2, album: Album, artist: Artist, cover: Cover, fade: Fade) -> None:
        assert track_v2.id == self.id
        assert track_v2.real_id == self.real_id
        assert track_v2.title == self.title
        assert track_v2.version_title == self.version_title
        assert track_v2.type == self.type
        assert track_v2.playable is self.playable
        assert track_v2.duration_ms == self.duration_ms
        assert track_v2.album == album
        assert track_v2.artists == [artist]
        assert track_v2.cover == cover
        assert track_v2.artist_cutout_cover == cover
        assert track_v2.fade == fade
        assert track_v2.lyrics_availability == self.lyrics_availability
        assert track_v2.available_for_options == self.available_for_options
        assert track_v2.disclaimers == self.disclaimers
        assert track_v2.child_content is self.child_content
        assert track_v2.remember_position is self.remember_position
        assert track_v2.has_trailer is self.has_trailer
        assert track_v2.track_source == self.track_source
        assert track_v2.pub_date == self.pub_date
        assert track_v2.background_video_id == self.background_video_id
        assert track_v2.ugc_artist_name == self.ugc_artist_name

    def test_de_json_none(self, client: Client) -> None:
        assert TrackV2.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert TrackV2.de_list([], client) == []

    def test_de_json_all(self, client: Client, album: Album, artist: Artist, cover: Cover, fade: Fade) -> None:
        json_dict: Dict[str, JSONType] = {
            'id': self.id,
            'realId': self.real_id,
            'title': self.title,
            'versionTitle': self.version_title,
            'type': self.type,
            'playable': self.playable,
            'durationMs': self.duration_ms,
            'album': album.to_dict(),
            'artists': [artist.to_dict()],
            'cover': cover.to_dict(),
            'artistCutoutCover': cover.to_dict(),
            'fade': fade.to_dict(),
            'lyricsAvailability': self.lyrics_availability,
            'availableForOptions': self.available_for_options,
            'disclaimers': self.disclaimers,
            'childContent': self.child_content,
            'rememberPosition': self.remember_position,
            'hasTrailer': self.has_trailer,
            'trackSource': self.track_source,
            'pubDate': self.pub_date,
            'backgroundVideoId': self.background_video_id,
            'ugcArtistName': self.ugc_artist_name,
        }

        result = TrackV2.de_json(json_dict, client)

        assert result is not None
        assert result.id == self.id
        assert result.real_id == self.real_id
        assert result.title == self.title
        assert result.version_title == self.version_title
        assert result.type == self.type
        assert result.playable is self.playable
        assert result.duration_ms == self.duration_ms
        assert result.album == album
        assert result.artists == [artist]
        assert result.cover == cover
        assert result.artist_cutout_cover == cover
        assert result.fade == fade
        assert result.lyrics_availability == self.lyrics_availability
        assert result.available_for_options == self.available_for_options
        assert result.disclaimers == self.disclaimers
        assert result.child_content is self.child_content
        assert result.remember_position is self.remember_position
        assert result.has_trailer is self.has_trailer
        assert result.track_source == self.track_source
        assert result.pub_date == self.pub_date
        assert result.background_video_id == self.background_video_id
        assert result.ugc_artist_name == self.ugc_artist_name

    def test_equality(self) -> None:
        a = TrackV2(id=self.id)
        b = TrackV2(id='other')
        c = TrackV2(id=self.id)

        assert a != b
        assert hash(a) != hash(b)
        assert a == c
