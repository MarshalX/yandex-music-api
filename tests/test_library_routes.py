import asyncio
from typing import Dict, List, Optional, Tuple, Union
from unittest.mock import AsyncMock, MagicMock

import pytest

from yandex_music import (
    Ad,
    AfterTrackAd,
    Artist,
    ClientAsync,
    CollectionSync,
    CollectionSyncPlaylistRevision,
    CollectionSyncType,
    FileDownloadInfo,
    FileInfoBatch,
    LibraryIds,
    LikedAlbumsPage,
    LikedArtistsPage,
    LyricView,
    LyricViewsStatus,
    Play,
    Playlist,
    Q2vSuggestionFeedback,
    SearchFeedback,
    SearchMixed,
    SearchMixedItem,
    SimilarEntityData,
    SimilarEntityItem,
    StreamsProgress,
    TrackAvailability,
    TracksAvailability,
    TrackSimilarEntities,
    TrackStream,
    TracksV2,
    TrackV2,
    TrackV2Error,
    UgcUpload,
)
from yandex_music.exceptions import BadRequestError
from yandex_music.utils.upload_file import UPLOAD_TIMEOUT

BASE = 'https://api.music.yandex.net'
NOW = '2024-01-01T12:00:00.000Z'
UID = 100500


def _make_client(http_method: str, result: object) -> Tuple[ClientAsync, AsyncMock]:
    send = AsyncMock(return_value=result)
    client = ClientAsync()
    client.account_uid = UID
    client._request = MagicMock(**{http_method: send})
    return client, send


class TestTracksRoutes:
    def test_plays(self) -> None:
        client, post = _make_client('post', 'ok')
        play = Play('radio-web', 'play-1', track_id='12345', total_played_seconds=0.0, pause=False)

        assert asyncio.run(client.plays(play, client_now=NOW)) is True

        event = {
            'timestamp': NOW,
            'from': 'radio-web',
            'playId': 'play-1',
            'trackId': '12345',
            'totalPlayedSeconds': 0.0,
            'pause': False,
        }
        post.assert_awaited_once_with(f'{BASE}/plays', params={'clientNow': NOW}, json={'plays': [event]})

    def test_plays_keeps_own_timestamp(self) -> None:
        client, post = _make_client('post', 'ok')
        plays = [Play('radio-web', 'play-1', timestamp='2023-01-01T00:00:00.000Z'), Play('radio-web', 'play-2')]

        assert asyncio.run(client.plays(plays, client_now=NOW)) is True

        events: List[Dict[str, str]] = post.call_args.kwargs['json']['plays']
        assert [event['timestamp'] for event in events] == ['2023-01-01T00:00:00.000Z', NOW]

    def test_file_info_batch(self) -> None:
        client, get = _make_client('get', {'downloadInfos': []})

        result = asyncio.run(client.tracks_file_info_batch(['12345', 67890], 'nq', ['mp3', 'aac'], 'encraw'))

        assert isinstance(result, FileInfoBatch)
        assert get.call_args.args == (f'{BASE}/get-file-info/batch',)
        params: Dict[str, str] = get.call_args.kwargs['params']
        assert params['trackIds'] == '12345,67890'
        assert params['codecs'] == 'mp3,aac'
        assert params['transports'] == 'encraw'
        assert len(params['sign']) == 43
        assert 'X-Yandex-Music-Client' in get.call_args.kwargs['headers']

    def test_availability(self) -> None:
        client, post = _make_client('post', {'availabilities': [{'trackId': '12345', 'available': False}]})

        result = asyncio.run(client.tracks_availability(['12345', 67890]))

        assert isinstance(result, TracksAvailability)
        post.assert_awaited_once_with(f'{BASE}/availability/tracks', params={'trackIds': '12345,67890'})

    def test_single_track(self) -> None:
        client, get = _make_client('get', {'downloadInfos': []})
        _ = asyncio.run(client.tracks_file_info_batch('12345'))
        _ = asyncio.run(client.tracks_file_info_v2_batch(67890))
        sent: List[str] = [call.kwargs['params']['trackIds'] for call in get.call_args_list]
        assert sent == ['12345', '67890']

        client, post = _make_client('post', {'availabilities': []})
        _ = asyncio.run(client.tracks_availability('12345'))
        post.assert_awaited_once_with(f'{BASE}/availability/tracks', params={'trackIds': '12345'})

        client, put = _make_client('put', {'tracks': []})
        _ = asyncio.run(client.tracks_v2('12345'))
        put.assert_awaited_once_with(f'{BASE}/tracks/v2/tracks/get-batch', json={'trackIds': ['12345']})

    @pytest.mark.parametrize(('prev_track_id', 'expected'), [(None, {}), ('67890', {'prevTrackId': '67890'})])
    def test_after_track(self, prev_track_id: Optional[str], expected: Dict[str, str]) -> None:
        client, get = _make_client('get', {})

        assert asyncio.run(client.after_track('12345', '1:2', prev_track_id=prev_track_id)) is None

        params: Dict[str, object] = get.call_args.args[1]
        assert params['nextTrackId'] == '12345'
        assert None not in params.values()
        assert {key: value for key, value in params.items() if key == 'prevTrackId'} == expected

    def test_lyric_views(self) -> None:
        client, post = _make_client('post', {'status': 'ok'})

        result = asyncio.run(client.lyric_views(LyricView('view-1', '12345', lyric_id=1, lyric_format='LRC')))

        assert result == LyricViewsStatus('ok')
        view = {'id': 'view-1', 'trackId': '12345', 'lyricId': 1, 'lyricFormat': 'LRC'}
        post.assert_awaited_once_with(f'{BASE}/lyric-views', json={'lyricViews': [view]})


class TestAdsRoutes:
    def test_after_track(self, after_track_ad: AfterTrackAd, ad: Ad) -> None:
        client, get = _make_client('get', {'ad': ad.to_dict()})

        result = asyncio.run(client.ads_after_track('12345', '67890', from_='web'))

        assert result == after_track_ad
        params = {'from': 'web', 'types': 'ad', 'nextTrackId': '12345', 'prevTrackId': '67890'}
        get.assert_awaited_once_with(f'{BASE}/after-track', params)

    def test_after_track_without_ad(self) -> None:
        client, get = _make_client('get', {})

        assert asyncio.run(client.ads_after_track(from_='web')) is None

        get.assert_awaited_once_with(f'{BASE}/after-track', {'from': 'web', 'types': 'ad'})

    def test_save(self) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.ads_save('12345', from_='web')) is True

        post.assert_awaited_once_with(f'{BASE}/ads/save-ads', params={'from': 'web', 'trackId': '12345', 'type': 'ad'})


class TestStreamsProgressRoutes:
    def test_sync(self) -> None:
        client, post = _make_client('post', {'lastSyncTimestamp': NOW, 'trackStreams': []})
        stream = TrackStream('12345', 10.5, 60.0, False, NOW)

        result = asyncio.run(client.streams_progress_sync(NOW, [stream]))

        assert isinstance(result, StreamsProgress)
        item = {'trackId': '12345', 'positionSec': 10.5, 'trackLengthSec': 60.0, 'finished': False, 'timestamp': NOW}
        body = {'trackStreams': [item], 'lastSyncTimestamp': NOW}
        post.assert_awaited_once_with(f'{BASE}/streams/progress/sync', json=body)

    def test_first_sync(self) -> None:
        client, post = _make_client('post', {'lastSyncTimestamp': NOW})

        _ = asyncio.run(client.streams_progress_sync())

        post.assert_awaited_once_with(
            f'{BASE}/streams/progress/sync', json={'lastSyncTimestamp': '1970-01-01T00:00:00.000Z', 'trackStreams': []}
        )

    def test_save_current(self) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.streams_progress_save_current('12345', 10.5, 60.0, True, NOW)) is True

        params = {'trackId': '12345', 'positionSec': 10.5, 'trackLengthSec': 60.0, 'finished': 'true', 'timestamp': NOW}
        post.assert_awaited_once_with(f'{BASE}/streams/progress/save-current', params=params)

    def test_marks(self) -> None:
        client, post = _make_client('post', None)

        async def mark() -> None:
            assert await client.streams_progress_mark_finished('12345') is True
            assert await client.streams_progress_mark_unfinished('12345') is True
            assert await client.streams_progress_mark_album_finished(678) is True
            assert await client.streams_progress_mark_album_unfinished(678) is True

        asyncio.run(mark())

        url = f'{BASE}/streams/progress'
        assert [(call.args[0], call.kwargs['params']) for call in post.await_args_list] == [
            (f'{url}/mark-finished', {'trackId': '12345'}),
            (f'{url}/mark-unfinished', {'trackId': '12345'}),
            (f'{url}/mark-album-finished', {'albumId': 678}),
            (f'{url}/mark-album-unfinished', {'albumId': 678}),
        ]


class TestCollectionRoutes:
    def test_all_ids(self) -> None:
        client, get = _make_client('get', {'defaultLibrary': {'12345': -1}, 'playlists': {'100500:3': 1}})

        result = asyncio.run(client.library_all_ids())

        assert result == LibraryIds(default_library={'12345': -1}, playlists={'100500:3': 1})
        get.assert_awaited_once_with(f'{BASE}/library/all-ids')

    def test_sync(self) -> None:
        client, post = _make_client('post', {'values': {'likedTracks': {'info': {'revision': 5}}}})

        result = asyncio.run(
            client.collection_sync({CollectionSyncType.LIKED_TRACKS: 0, CollectionSyncType.OWN_PLAYLISTS: None})
        )

        assert isinstance(result, CollectionSync)
        body = {'likedTracks': {'revision': 0}, 'ownPlaylists': {'allValuesRequired': True}}
        post.assert_awaited_once_with(f'{BASE}/collection/sync', json=body)

    def test_likes_albums_page(self) -> None:
        client, get = _make_client('get', {'albums': [], 'pager': {'page': 1, 'perPage': 20, 'total': 0}})

        result = asyncio.run(client.users_likes_albums_page(1, 20, 'year', 'asc', 'podcast'))

        assert isinstance(result, LikedAlbumsPage)
        params = {
            'rich': 'true',
            'page': 1,
            'pageSize': 20,
            'sort-by': 'year',
            'sort-order': 'asc',
            'metaType': 'podcast',
        }
        get.assert_awaited_once_with(f'{BASE}/users/{UID}/likes/albums/page', params)

    def test_likes_artists_page(self) -> None:
        client, get = _make_client('get', {'artists': [], 'pager': {'page': 0, 'perPage': 100, 'total': 0}})

        result = asyncio.run(client.users_likes_artists_page(user_id=7))

        assert isinstance(result, LikedArtistsPage)
        params = {'withTimestamps': 'true', 'page': 0, 'pageSize': 100}
        get.assert_awaited_once_with(f'{BASE}/users/7/likes/artists/page', params)


class TestSearchRoutes:
    def test_instant_mixed(self) -> None:
        client, get = _make_client('get', {'searchRequestId': 'request-1', 'results': []})

        result = asyncio.run(client.search_instant_mixed('рок', ['album', 'track'], 'album', 2, 10, nocorrect=True))

        assert isinstance(result, SearchMixed)
        params = {
            'text': 'рок',
            'type': 'album,track',
            'page': 2,
            'pageSize': 10,
            'nocorrect': 'true',
            'withBestResults': 'true',
            'withLikesCount': 'true',
            'filter': 'album',
        }
        get.assert_awaited_once_with(f'{BASE}/search/instant/mixed', params)

    def test_feedback(self) -> None:
        client, post = _make_client('post', 'ok')
        feedback = SearchFeedback('request-1', query='рок', click_type='play', timestamp=NOW, client_now=NOW, page=0)

        assert asyncio.run(client.search_feedback(feedback)) is True

        body: Dict[str, object] = {
            'timestamp': NOW,
            'clientNow': NOW,
            'searchRequestId': 'request-1',
            'query': 'рок',
            'clickType': 'play',
            'page': 0,
        }
        post.assert_awaited_once_with(f'{BASE}/search/feedback', json=body)

    def test_history(self) -> None:
        client, get = _make_client('get', [{'type': 'wave', 'wave': {'title': 'Рок'}}])

        result = asyncio.run(client.users_search_history(['wave', 'track']))

        assert len(result) == 1
        assert isinstance(result[0], SearchMixedItem)
        get.assert_awaited_once_with(f'{BASE}/users/{UID}/search-history', {'supportedTypes': 'wave,track'})

    def test_single_type(self) -> None:
        client, get = _make_client('get', [])

        _ = asyncio.run(client.users_search_history('wave'))

        get.assert_awaited_once_with(f'{BASE}/users/{UID}/search-history', {'supportedTypes': 'wave'})

    def test_history_clear(self) -> None:
        client, get = _make_client('get', 'ok')

        assert asyncio.run(client.users_search_history_clear()) is True
        get.assert_awaited_once_with(f'{BASE}/users/{UID}/search-history/clear')


class TestMetatagRoutes:
    @pytest.mark.parametrize(('with_likes_count', 'expected'), [(None, None), (True, 'true'), (False, 'false')])
    def test_likes_count(self, with_likes_count: Optional[bool], expected: Optional[str]) -> None:
        client, get = _make_client('get', {})

        _ = asyncio.run(client.metatag('fake', with_likes_count=with_likes_count))
        _ = asyncio.run(client.metatag_playlists('fake', with_likes_count=with_likes_count))

        sent: List[Optional[str]] = [call.args[1].get('withLikesCount') for call in get.call_args_list]
        assert sent == [expected, expected]


class TestUploadRoutes:
    def test_playlist_cover(self) -> None:
        client, upload = _make_client('upload', {'uid': UID, 'kind': 3})

        result = asyncio.run(client.users_playlists_cover_upload(3, b'image', 'cover.png'))

        assert isinstance(result, Playlist)
        url = f'{BASE}/users/{UID}/playlists/3/cover/upload'
        upload.assert_awaited_once_with(url, 'image', b'image', 'cover.png', UPLOAD_TIMEOUT)

    def test_upload_url(self) -> None:
        client, post = _make_client('post', {'post-target': 'https://loader.example.net/1', 'ugc-track-id': 'ugc-1'})

        result = asyncio.run(client.ugc_upload_url('song.mp3', 3, 'private'))

        assert result == UgcUpload(post_target='https://loader.example.net/1', ugc_track_id='ugc-1')
        params = {'uid': UID, 'playlist-id': f'{UID}:3', 'path': 'song.mp3', 'visibility': 'private'}
        post.assert_awaited_once_with(f'{BASE}/loader/upload-url', params=params)

    def test_upload_url_limit(self) -> None:
        client, _ = _make_client('post', 'TOO_MANY_FILES')

        with pytest.raises(BadRequestError, match='TOO_MANY_FILES'):
            _ = asyncio.run(client.ugc_upload_url('song.mp3', 3))

    def test_upload_file_without_token(self) -> None:
        client, upload = _make_client('upload', 'CREATED')
        target = UgcUpload(post_target='https://loader.example.net/1')

        assert asyncio.run(client.ugc_upload_file(target, b'song', 'song.mp3')) is True
        upload.assert_awaited_once_with(
            'https://loader.example.net/1', 'file', b'song', 'song.mp3', UPLOAD_TIMEOUT, with_authorization=False
        )

    def test_upload_file_without_target(self) -> None:
        client, _ = _make_client('upload', 'CREATED')

        with pytest.raises(ValueError, match='post_target'):
            _ = asyncio.run(client.ugc_upload_file(UgcUpload(), b'song', 'song.mp3'))

    def test_track_change(self) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.ugc_track_change('ugc-1', 'Исполнитель', 'Название')) is True
        body = {'artist': 'Исполнитель', 'title': 'Название'}
        post.assert_awaited_once_with(f'{BASE}/ugc/tracks/ugc-1/change', json=body)


class TestTracksV2Routes:
    def test_file_info(self) -> None:
        client, get = _make_client('get', {'trackId': '12345', 'urls': ['https://example.net/1']})

        result = asyncio.run(client.tracks_file_info_v2('12345', 'nq', ['mp3'], 'encraw'))

        assert isinstance(result, FileDownloadInfo)
        assert get.call_args.args == (f'{BASE}/resources/v2/file-info',)
        params: Dict[str, str] = get.call_args.kwargs['params']
        assert params['trackId'] == '12345'
        assert params['transports'] == 'encraw'
        assert 'X-Yandex-Music-Client' in get.call_args.kwargs['headers']

    def test_file_info_batch(self) -> None:
        client, get = _make_client('get', {'fileInfos': [{'trackId': '12345', 'urls': ['https://example.net/1']}]})

        result = asyncio.run(client.tracks_file_info_v2_batch(['12345', 67890]))

        assert isinstance(result, FileInfoBatch)
        assert result.file_infos is not None
        assert len(result.file_infos) == 1
        assert get.call_args.args == (f'{BASE}/resources/v2/file-info/batch',)
        params: Dict[str, str] = get.call_args.kwargs['params']
        assert params['trackIds'] == '12345,67890'

    def test_availability_sync(self) -> None:
        client, post = _make_client('post', {'availabilities': []})

        result = asyncio.run(client.tracks_availability_sync([TrackAvailability('12345', False)]))

        assert isinstance(result, TracksAvailability)
        body = {'tracks': [{'trackId': '12345', 'available': False}]}
        post.assert_awaited_once_with(f'{BASE}/availability/tracks/sync', json=body)

    def test_track(self) -> None:
        client, get = _make_client('get', {'id': '12345'})

        assert asyncio.run(client.track_v2(12345)) == TrackV2('12345')
        get.assert_awaited_once_with(f'{BASE}/tracks/v2/tracks/12345')

    def test_tracks(self) -> None:
        client, put = _make_client('put', {'tracks': [], 'errors': [{'id': '67890', 'error': 'not-found'}]})

        result = asyncio.run(client.tracks_v2([12345, '67890']))

        assert result == TracksV2(tracks=[], errors=[TrackV2Error('67890', 'not-found')])
        put.assert_awaited_once_with(f'{BASE}/tracks/v2/tracks/get-batch', json={'trackIds': ['12345', '67890']})

    def test_similar_entities(self) -> None:
        client, get = _make_client('get', {'items': [{'type': 'wave', 'data': {'artist': {'id': 41}}}]})

        result = asyncio.run(client.tracks_similar_entities('12345'))

        assert result == TrackSimilarEntities(items=[SimilarEntityItem('wave', SimilarEntityData(artist=Artist(41)))])
        get.assert_awaited_once_with(f'{BASE}/tracks/12345/similar-entities')


class TestCollectionChangeRoutes:
    def test_q2v_suggestions_feedback(self) -> None:
        client, post = _make_client('post', 'ok')
        event = Q2vSuggestionFeedback('CLICK', 'рок', 'request-1', 0, NOW)

        assert asyncio.run(client.search_q2v_suggestions_feedback(event)) is True

        item: Dict[str, object] = {
            'type': 'CLICK',
            'query': 'рок',
            'suggestionsRequestId': 'request-1',
            'position': 0,
            'timestamp': NOW,
        }
        post.assert_awaited_once_with(f'{BASE}/search/suggestions/q2v/feedback', json={'events': [item]})

    @pytest.mark.parametrize('clip_ids', [55, '55', [55]])
    def test_dislikes_clips_add(self, clip_ids: Union[int, str, List[Union[int, str]]]) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.users_dislikes_clips_add(clip_ids)) is True
        url = f'{BASE}/users/{UID}/dislikes/clips/actions/add'
        post.assert_awaited_once_with(url, json={'clips': [{'clipId': '55'}]})

    def test_playlist_change_position(self) -> None:
        client, post = _make_client('post', 'ok')

        assert asyncio.run(client.users_playlists_change_position(3, 0, 2)) is True
        url = f'{BASE}/users/{UID}/playlists/3/change-position'
        post.assert_awaited_once_with(url, params={'from': 0, 'to': 2})

    @pytest.mark.parametrize('result', ['error', None])
    def test_playlist_change_position_rejected(self, result: object) -> None:
        client, _ = _make_client('post', result)

        assert asyncio.run(client.users_playlists_change_position(3, 0, 2)) is False

    def test_playlist_cover_clear(self) -> None:
        client, post = _make_client('post', {'uid': UID, 'kind': 3})

        assert isinstance(asyncio.run(client.users_playlists_cover_clear(3)), Playlist)
        post.assert_awaited_once_with(f'{BASE}/users/{UID}/playlists/3/cover/clear')

    def test_sync_known_playlists(self) -> None:
        client, post = _make_client('post', {'values': {}})
        known = CollectionSyncPlaylistRevision('100500', '3', revision=5, snapshot=7)
        full = CollectionSyncPlaylistRevision('100500', '4', revision=1, snapshot=1, all_values_required=True)

        _ = asyncio.run(client.collection_sync({}, liked_playlists=[known], own_playlists=[known, full]))

        known_item = {'uid': '100500', 'kind': '3', 'revision': 5, 'snapshot': 7}
        full_item = {'uid': '100500', 'kind': '4', 'revision': 1, 'snapshot': 1, 'allValuesRequired': True}
        body = {'likedPlaylists': {'playlists': [known_item]}, 'ownPlaylists': {'playlists': [known_item, full_item]}}
        post.assert_awaited_once_with(f'{BASE}/collection/sync', json=body)


class TestActionsWithEmptyResponse:
    @pytest.mark.parametrize('result', [None, {}, 'ok'])
    def test_success(self, result: object) -> None:
        client, _ = _make_client('post', result)
        client._request.get = AsyncMock(return_value=result)
        client._request.upload = AsyncMock(return_value=result)
        target = UgcUpload(post_target='https://loader.example.net/1')

        async def run() -> None:
            assert await client.plays(Play('radio-web', 'play-1')) is True
            assert await client.search_feedback(SearchFeedback('request-1')) is True
            assert await client.search_q2v_suggestions_feedback([]) is True
            assert await client.users_search_history_clear() is True
            assert await client.users_dislikes_clips_add(55) is True
            assert await client.streams_progress_save_current('12345', 1.0, 2.0) is True
            assert await client.ugc_track_change('ugc-1', 'Исполнитель', 'Название') is True
            assert await client.ugc_upload_file(target, b'song', 'song.mp3') is True

        asyncio.run(run())
