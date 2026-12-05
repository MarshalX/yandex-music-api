from typing import Dict, List, Optional

from yandex_music import (
    AlbumActionButton,
    Artist,
    Brand,
    Client,
    Contest,
    Cover,
    CoverDerivedColors,
    CustomWave,
    JSONType,
    MadeFor,
    MadeForUser,
    OpenGraphData,
    Pager,
    PlayCounter,
    Playlist,
    PlaylistAbsence,
    TrackId,
    TrackShort,
    User,
)
from yandex_music.utils.schema_mismatch import SchemaMismatch, reset_reported


class TestPlaylist:
    uid = 503646255
    kind = 69814820
    title = 'Плейлист дня'
    track_count = 57
    tags: List[Dict[str, str]] = []
    revision = 0
    snapshot = 1
    visibility = 'public'
    collective = False
    url_part = 'daily'
    created = '2018-04-29T21:00:00+00:00'
    modified = '2019-11-09T03:00:00+00:00'
    available = True
    is_banner = False
    is_premiere = False
    duration_ms = 12402690
    og_image = 'avatars.yandex.net/get-music-user-playlist/38125/q0ahkhfQE3neTk/%%?1572609906461'
    og_title = 'Плейлист дня'
    og_description = 'Слушайте с пользой: подкасты, которые могут вам понравиться'
    image = ''
    background_color = ''
    text_color = ''
    id_for_from = 'playlist_of_the_day'
    dummy_description = 'Слушайте интересные подкасты, чтобы мы могли узнать вас получше и\\xa0собрать этот плейлист'
    dummy_page_description = (
        'Чтобы собрать для вас этот плейлист, мы должны узнать вас чуточку поближе. Слушайте больше!'
    )
    metrika_id = 666666
    coauthors = [1130000003905541]
    prerolls: List[JSONType] = []
    likes_count = 1
    generated_playlist_type = 'playlistOfTheDay'
    animated_cover_uri = 'avatars.yandex.net/get-music-user-playlist/30088/q0ahjvoZK5FT4A/%%'
    ever_played = True
    description = 'Каждый день — новый. Каждый день — ваш!'
    description_formatted = 'Каждый день — новый. Каждый день — ваш!'
    playlist_uuid = '5d06568a-9430-1df3-e066-6a32cf34d639'
    type = 'missedLikes'
    ready = True
    is_for_from: JSONType = None
    regions: Optional[List[str]] = None
    artist_playlist_type = 'TOP'
    child_content = False
    personal_color = 100

    def test_expected_values(
        self,
        playlist: Playlist,
        user: User,
        cover: Cover,
        made_for: MadeFor,
        track_short: TrackShort,
        play_counter: PlayCounter,
        playlist_absence: PlaylistAbsence,
        playlist_without_nested_playlists: Playlist,
        artist: Artist,
        track_id: TrackId,
        contest: Contest,
        open_graph_data: OpenGraphData,
        brand: Brand,
        custom_wave: CustomWave,
        pager: Pager,
        album_action_button: AlbumActionButton,
        cover_derived_colors: CoverDerivedColors,
        made_for_user: MadeForUser,
    ) -> None:
        assert playlist.owner == user
        assert playlist.uid == self.uid
        assert playlist.kind == self.kind
        assert playlist.title == self.title
        assert playlist.track_count == self.track_count
        assert playlist.cover == cover
        assert playlist.made_for == made_for
        assert playlist.play_counter == play_counter
        assert playlist.playlist_absence == playlist_absence
        assert playlist.tags == self.tags
        assert playlist.revision == self.revision
        assert playlist.snapshot == self.snapshot
        assert playlist.visibility == self.visibility
        assert playlist.collective == self.collective
        assert playlist.url_part == self.url_part
        assert playlist.created == self.created
        assert playlist.modified == self.modified
        assert playlist.available == self.available
        assert playlist.is_banner == self.is_banner
        assert playlist.is_premiere == self.is_premiere
        assert playlist.duration_ms == self.duration_ms
        assert playlist.og_image == self.og_image
        assert playlist.og_title == self.og_title
        assert playlist.og_description == self.og_description
        assert playlist.image == self.image
        assert playlist.cover_without_text == cover
        assert playlist.contest == contest
        assert playlist.background_color == self.background_color
        assert playlist.text_color == self.text_color
        assert playlist.id_for_from == self.id_for_from
        assert playlist.dummy_description == self.dummy_description
        assert playlist.dummy_page_description == self.dummy_page_description
        assert playlist.dummy_cover == cover
        assert playlist.dummy_rollover_cover == cover
        assert playlist.og_data == open_graph_data
        assert playlist.branding == brand
        assert playlist.metrika_id == self.metrika_id
        assert playlist.coauthors == self.coauthors
        assert playlist.top_artist == [artist]
        assert playlist.recent_tracks == [track_id]
        assert playlist.tracks == [track_short]
        assert playlist.prerolls == self.prerolls
        assert playlist.likes_count == self.likes_count
        assert playlist.similar_playlists == [playlist_without_nested_playlists]
        assert playlist.last_owner_playlists == [playlist_without_nested_playlists]
        assert playlist.generated_playlist_type == self.generated_playlist_type
        assert playlist.animated_cover_uri == self.animated_cover_uri
        assert playlist.ever_played == self.ever_played
        assert playlist.description == self.description
        assert playlist.description_formatted == self.description_formatted
        assert playlist.playlist_uuid == self.playlist_uuid
        assert playlist.type == self.type
        assert playlist.ready == self.ready
        assert playlist.is_for_from == self.is_for_from
        assert playlist.regions == self.regions
        assert playlist.custom_wave == custom_wave
        assert playlist.pager == pager
        assert playlist.action_button == album_action_button
        assert playlist.artist_playlist_type == self.artist_playlist_type
        assert playlist.child_content == self.child_content
        assert playlist.derived_colors == cover_derived_colors
        assert playlist.made_for_user == made_for_user
        assert playlist.personal_color == self.personal_color

    def test_de_json_none(self, client: Client) -> None:
        assert Playlist.de_json({}, client) is None

    def test_de_list_none(self, client: Client) -> None:
        assert Playlist.de_list([], client) == []

    def test_de_json_required(self) -> None:
        json_dict: Dict[str, JSONType] = {'kind': self.kind}
        playlist = Playlist.de_json(json_dict, Client(strict=True))
        assert playlist is not None

        assert playlist.kind == self.kind
        assert playlist.cover is None
        assert playlist.owner is None
        assert playlist.made_for is None
        assert playlist.play_counter is None
        assert playlist.playlist_absence is None

    def test_de_json_all(
        self,
        client: Client,
        user: User,
        cover: Cover,
        made_for: MadeFor,
        track_short: TrackShort,
        play_counter: PlayCounter,
        playlist_absence: PlaylistAbsence,
        playlist_without_nested_playlists: Playlist,
        artist: Artist,
        track_id: TrackId,
        contest: Contest,
        open_graph_data: OpenGraphData,
        brand: Brand,
        custom_wave: CustomWave,
        pager: Pager,
        album_action_button: AlbumActionButton,
        cover_derived_colors: CoverDerivedColors,
        made_for_user: MadeForUser,
    ) -> None:
        json_dict: Dict[str, JSONType] = {
            'owner': user.to_dict(),
            'uid': self.uid,
            'kind': self.kind,
            'title': self.title,
            'track_count': self.track_count,
            'cover': cover.to_dict(),
            'made_for': made_for.to_dict(),
            'play_counter': play_counter.to_dict(),
            'playlist_absence': playlist_absence.to_dict(),
            'tags': [dict(tag) for tag in self.tags],
            'revision': self.revision,
            'snapshot': self.snapshot,
            'visibility': self.visibility,
            'collective': self.collective,
            'created': self.created,
            'modified': self.modified,
            'available': self.available,
            'is_banner': self.is_banner,
            'is_premiere': self.is_premiere,
            'duration_ms': self.duration_ms,
            'og_image': self.og_image,
            'tracks': [track_short.to_dict()],
            'prerolls': self.prerolls,
            'likes_count': self.likes_count,
            'generated_playlist_type': self.generated_playlist_type,
            'url_part': self.url_part,
            'animated_cover_uri': self.animated_cover_uri,
            'ever_played': self.ever_played,
            'description': self.description,
            'description_formatted': self.description_formatted,
            'is_for_from': self.is_for_from,
            'regions': self.regions,
            'og_title': self.og_title,
            'image': self.image,
            'id_for_from': self.id_for_from,
            'background_color': self.background_color,
            'text_color': self.text_color,
            'cover_without_text': cover.to_dict(),
            'coauthors': self.coauthors,
            'similar_playlists': [playlist_without_nested_playlists.to_dict()],
            'last_owner_playlists': [playlist_without_nested_playlists.to_dict()],
            'og_description': self.og_description,
            'top_artist': [artist.to_dict()],
            'recent_tracks': [track_id.to_dict()],
            'metrika_id': self.metrika_id,
            'contest': contest.to_dict(),
            'dummy_description': self.dummy_description,
            'dummy_page_description': self.dummy_page_description,
            'dummy_cover': cover.to_dict(),
            'dummy_rollover_cover': cover.to_dict(),
            'og_data': open_graph_data.to_dict(),
            'branding': brand.to_dict(),
            'playlist_uuid': self.playlist_uuid,
            'type': self.type,
            'ready': self.ready,
            'custom_wave': custom_wave.to_dict(),
            'pager': pager.to_dict(),
            'actionButton': album_action_button.to_dict(),
            'artistPlaylistType': self.artist_playlist_type,
            'childContent': self.child_content,
            'derivedColors': cover_derived_colors.to_dict(),
            'madeForUser': made_for_user.to_dict(),
            'personalColor': self.personal_color,
        }
        playlist = Playlist.de_json(json_dict, client)
        assert playlist is not None

        assert playlist.owner == user
        assert playlist.uid == self.uid
        assert playlist.kind == self.kind
        assert playlist.title == self.title
        assert playlist.track_count == self.track_count
        assert playlist.cover == cover
        assert playlist.made_for == made_for
        assert playlist.play_counter == play_counter
        assert playlist.playlist_absence == playlist_absence
        assert playlist.tags == self.tags
        assert playlist.revision == self.revision
        assert playlist.snapshot == self.snapshot
        assert playlist.visibility == self.visibility
        assert playlist.collective == self.collective
        assert playlist.url_part == self.url_part
        assert playlist.created == self.created
        assert playlist.modified == self.modified
        assert playlist.available == self.available
        assert playlist.is_banner == self.is_banner
        assert playlist.is_premiere == self.is_premiere
        assert playlist.duration_ms == self.duration_ms
        assert playlist.og_image == self.og_image
        assert playlist.og_title == self.og_title
        assert playlist.og_description == self.og_description
        assert playlist.image == self.image
        assert playlist.cover_without_text == cover
        assert playlist.contest == contest
        assert playlist.background_color == self.background_color
        assert playlist.text_color == self.text_color
        assert playlist.id_for_from == self.id_for_from
        assert playlist.dummy_description == self.dummy_description
        assert playlist.dummy_page_description == self.dummy_page_description
        assert playlist.dummy_cover == cover
        assert playlist.dummy_rollover_cover == cover
        assert playlist.og_data == open_graph_data
        assert playlist.branding == brand
        assert playlist.metrika_id == self.metrika_id
        assert playlist.coauthors == self.coauthors
        assert playlist.top_artist == [artist]
        assert playlist.recent_tracks == [track_id]
        assert playlist.tracks == [track_short]
        assert playlist.prerolls == self.prerolls
        assert playlist.likes_count == self.likes_count
        assert playlist.similar_playlists == [playlist_without_nested_playlists]
        assert playlist.last_owner_playlists == [playlist_without_nested_playlists]
        assert playlist.generated_playlist_type == self.generated_playlist_type
        assert playlist.animated_cover_uri == self.animated_cover_uri
        assert playlist.ever_played == self.ever_played
        assert playlist.description == self.description
        assert playlist.description_formatted == self.description_formatted
        assert playlist.playlist_uuid == self.playlist_uuid
        assert playlist.type == self.type
        assert playlist.ready == self.ready
        assert playlist.is_for_from == self.is_for_from
        assert playlist.regions == self.regions
        assert playlist.custom_wave == custom_wave
        assert playlist.pager == pager
        assert playlist.action_button == album_action_button
        assert playlist.artist_playlist_type == self.artist_playlist_type
        assert playlist.child_content == self.child_content
        assert playlist.derived_colors == cover_derived_colors
        assert playlist.made_for_user == made_for_user
        assert playlist.personal_color == self.personal_color

    def test_de_json_playlist_absense_typo_not_reported(self, playlist_absence: PlaylistAbsence) -> None:
        reports: List[SchemaMismatch] = []
        client = Client(report_unknown_fields=True, on_schema_mismatch=reports.append)
        reset_reported()

        playlist = Playlist.de_json({'kind': self.kind, 'playlistAbsense': playlist_absence.to_dict()}, client)
        assert playlist is not None

        assert playlist.playlist_absence == playlist_absence
        assert reports == []

    def test_equality(
        self,
        user: User,
        cover: Cover,
        made_for: MadeFor,
        play_counter: PlayCounter,
        playlist_absence: PlaylistAbsence,
    ) -> None:
        a = Playlist(cover, user, made_for, play_counter, playlist_absence)
        b = Playlist(cover, user, made_for, play_counter, None)
        c = Playlist(None, user, made_for, play_counter, playlist_absence)
        d = Playlist(cover, user, made_for, play_counter, playlist_absence)

        assert a != b != c
        assert hash(a) != hash(b) != hash(c)
        assert a is not b is not c

        assert a == d
