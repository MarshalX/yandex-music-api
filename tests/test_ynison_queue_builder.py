import asyncio
from typing import Callable, Dict, List, Optional, Sequence

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music import JSONType
from yandex_music.exceptions import NetworkError, YnisonError, YnisonUnsupportedError
from yandex_music.ynison import QueueBuilder, QueueBuilderAsync, WaveQueueSource, WaveQueueSourceAsync
from yandex_music.ynison._core.commands import PlayQueueCommand
from yandex_music.ynison._sources import collection
from yandex_music.ynison.playback import (
    Analytics,
    Queue,
    QueueItem,
    RepeatMode,
    Source,
    StartOptions,
    WaveSession,
)

from .ynison_api_fake import FakeApi, make_sequence, make_track
from .ynison_session_harness import SessionHarness

Build = Callable[[Source, Optional[StartOptions]], Queue]
Extend = Callable[[Queue], Sequence[QueueItem]]

TRACKS_PATH = '/rotor/session/fake-session/tracks'


@pytest.fixture
def api() -> FakeApi:
    return FakeApi()


@pytest.fixture(params=['sync', 'async'])
def is_async(request: pytest.FixtureRequest) -> bool:
    if request.param == 'async':
        _ = pytest.importorskip('aiohttp')

    return bool(request.param == 'async')


@pytest.fixture
def build(api: FakeApi, is_async: bool) -> Build:
    if is_async:
        builder_async = QueueBuilderAsync(api.make_client_async())
        return lambda source, options: asyncio.run(builder_async.build(source, options))

    return QueueBuilder(api.make_client()).build


@pytest.fixture(params=['source', 'builder'])
def extend(api: FakeApi, is_async: bool, request: pytest.FixtureRequest) -> Extend:
    is_builder = str(request.param) == 'builder'

    if is_async:
        client_async = api.make_client_async()
        source_async = QueueBuilderAsync(client_async) if is_builder else WaveQueueSourceAsync(client_async)
        return lambda queue: asyncio.run(source_async.extend(queue))

    client = api.make_client()
    source = QueueBuilder(client) if is_builder else WaveQueueSource(client)

    return source.extend


def _ids(items: Sequence[QueueItem]) -> List[str]:
    return [item.id for item in items]


def _make_wave_queue(*track_ids: str, recommended: Sequence[str] = ()) -> Queue:
    source = Source.wave(['user:onyourwave'])
    items = [QueueItem(track_id, album_id='500', batch_id='batch-0', source=source) for track_id in track_ids]
    wave = WaveSession('fake-session', source.seeds, tuple(QueueItem(track_id) for track_id in recommended))

    return Queue.from_items(items, source=source, current_index=len(items) - 1, wave=wave)


def _reply_playlist(api: FakeApi, count: int, missing_from: int) -> None:
    api.reply('/users/100/playlists/3', _make_playlist(*[_make_short(number, 500, False) for number in range(count)]))
    batches: List[JSONType] = [
        [make_track(number) for number in range(start, min(start + 250, count, missing_from))]
        for start in range(0, count, 250)
    ]
    api.reply('/tracks', *batches)


def _make_playlist(*tracks: JSONType) -> JSONType:
    return {'uid': 100, 'kind': 3, 'title': 'fake', 'tracks': list(tracks)}


def _make_short(track_id: int, album_id: int, is_full: bool) -> JSONType:
    short: Dict[str, JSONType] = {
        'id': track_id,
        'albumId': album_id,
        'timestamp': '2024-01-01T00:00:00+00:00',
    }

    return {**short, 'track': make_track(track_id)} if is_full else short


class TestCollections:
    def test_album(self, api: FakeApi, build: Build) -> None:
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[make_track(1), make_track(2)], [make_track(3)]]})
        source = Source.album('500')

        queue = build(source, StartOptions(index=1, repeat_mode=RepeatMode.ALL))

        assert _ids(queue.items) == ['1', '2', '3']
        assert (queue.current_index, queue.live_index) == (1, 3)
        assert queue.repeat_mode is RepeatMode.ALL
        assert queue.source == source
        assert queue.wave is None
        assert queue.items[0].album_id == '500'
        assert queue.items[0].duration_ms == 180000
        assert queue.items[0].source == source

    def test_default_options(self, api: FakeApi, build: Build) -> None:
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[make_track(1), make_track(2)]]})

        assert build(Source.album('500'), None).current_index == 0

    def test_unavailable_tracks_shift_index(self, api: FakeApi, build: Build) -> None:
        volume: List[JSONType] = [make_track(1, available=False), make_track(2), make_track(3, available=False)]
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[*volume, make_track(4)]]})

        expected = {0: '2', 1: '2', 2: '4', 3: '4'}
        for index, track_id in expected.items():
            current = build(Source.album('500'), StartOptions(index=index)).current_item
            assert current is not None
            assert current.id == track_id

    @pytest.mark.parametrize(('index', 'expected'), [(0, False), (1, True), (2, False), (None, False)])
    def test_replaced_start_is_marked(self, api: FakeApi, build: Build, index: Optional[int], expected: bool) -> None:
        tracks = [make_track(1), make_track(2, available=False), make_track(3)]
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [tracks]})

        assert build(Source.album('500'), StartOptions(index=index)).is_start_replaced == expected

    def test_unavailable_last_track(self, api: FakeApi, build: Build) -> None:
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[make_track(1), make_track(2, available=False)]]})

        assert build(Source.album('500'), StartOptions(index=1)).current_index == 0

    @pytest.mark.parametrize('index', [-1, 1])
    def test_wrong_index(self, api: FakeApi, build: Build, index: int) -> None:
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[make_track(1)]]})

        with pytest.raises(YnisonError, match='вне источника'):
            _ = build(Source.album('500'), StartOptions(index=index))

    def test_shuffle_starts_from_random_track(
        self, api: FakeApi, build: Build, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def pick_last(count: int) -> int:
            return count - 1

        monkeypatch.setattr(collection.secrets, 'randbelow', pick_last)
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[make_track(1), make_track(2), make_track(3)]]})

        assert build(Source.album('500'), StartOptions(shuffle=True)).current_index == 2
        assert build(Source.album('500'), StartOptions(shuffle=True, index=1)).current_index == 1

    @pytest.mark.parametrize('volumes', [None, [], [[]], [[make_track(1, available=False)]]])
    def test_nothing_to_play(self, api: FakeApi, build: Build, volumes: JSONType) -> None:
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': volumes})

        with pytest.raises(YnisonError, match='нет доступных треков'):
            _ = build(Source.album('500'), None)

    def test_playlist_loads_missing_tracks(self, api: FakeApi, build: Build) -> None:
        api.reply(
            '/users/100/playlists/3',
            _make_playlist(_make_short(1, 501, True), _make_short(2, 502, False), _make_short(3, 503, False)),
        )
        api.reply('/tracks', [make_track(3), make_track(2)])

        queue = build(Source.playlist('100:3'), None)

        assert [(item.id, item.album_id) for item in queue.items] == [('1', '501'), ('2', '502'), ('3', '503')]
        assert api.calls[-1].body['track-ids'] == ['2:502', '3:503']

    def test_playlist_by_uuid(self, api: FakeApi, build: Build) -> None:
        api.reply('/playlist/fake-uuid', _make_playlist(_make_short(1, 501, True)))

        assert _ids(build(Source.playlist('fake-uuid'), None).items) == ['1']
        assert api.paths == ['/playlist/fake-uuid']

    def test_playlist_filter_is_unsupported(self, api: FakeApi, build: Build) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = build(Source.playlist('100:3', filter_id='fake'), None)

        assert api.calls == []

    @pytest.mark.parametrize(
        ('pages', 'expected'),
        [
            ([['1', '2'], ['3'], []], ['1', '2', '3']),
            ([['1', '2'], ['2', '3'], ['1', '3']], ['1', '2', '3']),
            ([['1', '2']], ['1', '2']),
        ],
    )
    def test_artist(self, api: FakeApi, build: Build, pages: List[JSONType], expected: List[str]) -> None:
        api.reply('/artists/700/track-ids', *pages)
        api.reply('/tracks', [make_track(3), make_track(2), make_track(1)])

        assert _ids(build(Source.artist('700'), None).items) == expected
        assert [call.params['page'] for call in api.get_calls('/artists/700/track-ids')] == list(
            range(max(2, len(pages)))
        )

    def test_tracks_are_loaded_in_batches(self, api: FakeApi, build: Build, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(collection, 'TRACKS_BATCH_SIZE', 2)
        api.reply('/artists/700/track-ids', ['1', '2', '3'], [])
        api.reply('/tracks', [make_track(2), make_track(1)], [make_track(3)])

        assert _ids(build(Source.artist('700'), None).items) == ['1', '2', '3']
        assert [call.body['track-ids'] for call in api.get_calls('/tracks')] == [['1', '2'], ['3']]

    @pytest.mark.parametrize(
        ('count', 'message'),
        [
            (1, 'нет доступных треков'),
            (250, 'не вернул ни одного трека из 250'),
            (500, 'не вернул ни одного трека из 250'),
        ],
    )
    def test_empty_last_batch_is_error(self, api: FakeApi, build: Build, count: int, message: str) -> None:
        _reply_playlist(api, count, missing_from=(count - 1) // 250 * 250)

        with pytest.raises(YnisonError, match=message):
            _ = build(Source.playlist('100:3'), None)

    def test_empty_short_batch_is_skipped(self, api: FakeApi, build: Build, caplog: pytest.LogCaptureFixture) -> None:
        _reply_playlist(api, 251, missing_from=250)

        queue = build(Source.playlist('100:3'), StartOptions(index=0))

        assert _ids(queue.items) == [str(number) for number in range(250)]
        assert 'не вернул треков: 1 из 1' in caplog.text

    @pytest.mark.parametrize('count', [250, 251, 500])
    def test_start_from_missing_last_track(self, api: FakeApi, build: Build, count: int) -> None:
        _reply_playlist(api, count, missing_from=count - 1)

        queue = build(Source.playlist('100:3'), StartOptions(index=count - 1, position_ms=90_000))

        assert len(queue.items) == count - 1
        assert queue.current_index == count - 2
        assert queue.is_start_replaced

    @pytest.mark.parametrize('count', [251, 500])
    def test_playlist_without_tracks(self, api: FakeApi, build: Build, count: int) -> None:
        _reply_playlist(api, count, missing_from=0)

        with pytest.raises(YnisonError, match='не вернул ни одного трека'):
            _ = build(Source.playlist('100:3'), None)

    def test_missing_tracks_are_logged(self, api: FakeApi, build: Build, caplog: pytest.LogCaptureFixture) -> None:
        api.reply('/artists/700/track-ids', ['70001', '70002', '70003'], [])
        api.reply('/tracks', [make_track('70002')])

        assert _ids(build(Source.artist('700'), None).items) == ['70002']
        assert 'не вернул треков: 2 из 3' in caplog.text
        assert '70001' not in caplog.text

    def test_replaced_track_is_found_by_real_id(
        self, api: FakeApi, build: Build, caplog: pytest.LogCaptureFixture
    ) -> None:
        api.reply('/users/100/playlists/3', _make_playlist(_make_short(1, 501, False), _make_short(2, 502, False)))
        api.reply('/tracks', [{**make_track(9), 'realId': '1'}, {**make_track(2), 'realId': '2'}])

        assert _ids(build(Source.playlist('100:3'), None).items) == ['9', '2']
        assert 'yandex_music.ynison' not in [record.name for record in caplog.records]

    def test_similar_tracks(self, api: FakeApi, build: Build) -> None:
        api.reply('/tracks/1/similar', {'track': make_track(1), 'similarTracks': [make_track(2), make_track(3)]})

        assert _ids(build(Source.similar_tracks('1', 'fake'), None).items) == ['2', '3']

    @pytest.mark.parametrize('source', [Source(), Source.generative('fake'), Source.fm_radio('fake')])
    def test_unsupported_source(self, api: FakeApi, build: Build, source: Source) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = build(source, None)

        assert api.calls == []

    def test_analytics(self, api: FakeApi, build: Build) -> None:
        analytics = Analytics('fake-from', 'fake-navigation', 'fake-action')
        api.reply('/albums/500/with-tracks', {'id': 500, 'volumes': [[make_track(1)]]})

        queue = build(Source(type=Source.album('500').type, id='500', analytics=analytics), None)

        assert queue.analytics == analytics
        assert queue.items[0].analytics == analytics

    def test_network_error(self, api: FakeApi, build: Build) -> None:
        api.reply('/albums/500/with-tracks', NetworkError('fake'))

        with pytest.raises(NetworkError):
            _ = build(Source.album('500'), None)


class TestWaveStart:
    @pytest.fixture(autouse=True)
    def _session(self, api: FakeApi) -> None:
        api.reply(
            '/rotor/session/new',
            {'radioSessionId': 'fake-session', 'batchId': 'batch-1', 'sequence': make_sequence(1, 2, 2, 3)},
        )

    def test_first_track_and_recommendations(self, api: FakeApi, build: Build) -> None:
        queue = build(Source.wave(['user:onyourwave', 'settingDiversity:discover']), None)

        assert queue.wave is not None
        assert queue.wave.session_id == 'fake-session'
        assert queue.wave.seeds == ('user:onyourwave', 'settingDiversity:discover')
        assert _ids(queue.items) == ['1']
        assert _ids(queue.wave.recommended) == ['2', '3']
        assert (queue.current_index, queue.live_index) == (0, 0)
        assert queue.items[0].batch_id == 'batch-1'
        assert api.calls[0].body['seeds'] == ['user:onyourwave', 'settingDiversity:discover']
        assert api.calls[0].body['queue'] == []

    def test_known_tracks(self, api: FakeApi, build: Build) -> None:
        options = StartOptions(
            index=0, items=(QueueItem('8', '508'), QueueItem('9')), recommended=(QueueItem('2', batch_id='old'),)
        )

        queue = build(Source.wave(['fake:seed']), options)

        assert queue.wave is not None
        assert _ids(queue.items) == ['8', '9']
        assert (queue.current_index, queue.live_index) == (0, 0)
        assert _ids(queue.wave.recommended) == ['2', '1', '3']
        assert [item.batch_id for item in queue.wave.recommended] == ['old', 'batch-1', 'batch-1']
        assert api.calls[0].body['queue'] == ['8:508', '9', '2']

    def test_starts_from_known_recommendation(self, build: Build) -> None:
        options = StartOptions(items=(QueueItem('8'),), recommended=(QueueItem('9'),))

        queue = build(Source.wave(['fake:seed']), options)

        assert _ids(queue.items) == ['8', '9']
        assert (queue.current_index, queue.live_index) == (1, 1)

    def test_starts_from_last_known_track(self, build: Build) -> None:
        queue = build(Source.wave(['fake:seed']), StartOptions(items=(QueueItem('8'), QueueItem('9'))))

        assert _ids(queue.items) == ['8', '9']
        assert (queue.current_index, queue.live_index) == (1, 1)

    @pytest.mark.parametrize('index', [None, 0])
    def test_starts_from_received_recommendation(self, build: Build, index: Optional[int]) -> None:
        options = StartOptions(index=index, items=(QueueItem('8'), QueueItem('9')), from_recommendation=True)

        queue = build(Source.wave(['fake:seed']), options)

        assert queue.wave is not None
        assert _ids(queue.items) == ['8', '9', '1']
        assert (queue.current_index, queue.live_index) == (2, 2)
        assert _ids(queue.wave.recommended) == ['2', '3']

    def test_no_recommendation_to_start_from(self, api: FakeApi, build: Build) -> None:
        api.reply('/rotor/session/new', {'radioSessionId': 'fake-session', 'batchId': 'batch-1', 'sequence': []})

        with pytest.raises(YnisonError, match='нет рекомендаций'):
            _ = build(Source.wave(['fake:seed']), StartOptions(items=(QueueItem('8'),), from_recommendation=True))

    @pytest.mark.parametrize(('live_index', 'expected'), [(0, 1), (2, 2), (9, 2)])
    def test_live_index(self, build: Build, live_index: int, expected: int) -> None:
        items = (QueueItem('7'), QueueItem('8'), QueueItem('9'))

        queue = build(Source.wave(['fake:seed']), StartOptions(index=1, items=items, live_index=live_index))

        assert (queue.current_index, queue.live_index) == (1, expected)

    def test_wrong_index(self, build: Build) -> None:
        with pytest.raises(YnisonError, match='вне очереди'):
            _ = build(Source.wave(['fake:seed']), StartOptions(index=1, items=(QueueItem('8'),)))

    def test_index_without_items(self, api: FakeApi, build: Build) -> None:
        with pytest.raises(YnisonError, match='начальные треки'):
            _ = build(Source.wave(['fake:seed']), StartOptions(index=2))

        assert api.calls == []

    @pytest.mark.parametrize('options', [StartOptions(index=0), StartOptions(index=2, from_recommendation=True)])
    def test_first_index_without_items(self, build: Build, options: StartOptions) -> None:
        assert build(Source.wave(['fake:seed']), options).current_index == 0

    def test_no_seeds(self, api: FakeApi, build: Build) -> None:
        with pytest.raises(YnisonError, match='сид'):
            _ = build(Source.wave([]), None)

        assert api.calls == []

    def test_empty_batch(self, api: FakeApi, build: Build) -> None:
        api.reply('/rotor/session/new', {'radioSessionId': 'fake-session', 'batchId': 'batch-1', 'sequence': []})

        with pytest.raises(YnisonError, match='нет доступных треков'):
            _ = build(Source.wave(['fake:seed']), None)

    def test_no_session(self, api: FakeApi, build: Build) -> None:
        api.reply('/rotor/session/new', {'sequence': make_sequence(1)})

        with pytest.raises(YnisonError, match='не создал'):
            _ = build(Source.wave(['fake:seed']), None)


class TestWaveExtension:
    def test_new_recommendations(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(3, 4)})
        queue = _make_wave_queue('1', '2')

        items = extend(queue)

        assert [(item.id, item.batch_id, item.source) for item in items] == [
            ('3', 'batch-1', queue.source),
            ('4', 'batch-1', queue.source),
        ]
        assert api.calls[0].body == {'queue': ['1:500', '2:500']}

    def test_state_recommendations_go_first(self, api: FakeApi, extend: Extend) -> None:
        assert len(extend(_make_wave_queue('1', recommended=['2']))) == 0
        assert api.calls == []

    def test_queue_without_wave(self, api: FakeApi, extend: Extend) -> None:
        assert len(extend(Queue.from_items([QueueItem('1')]))) == 0
        assert api.calls == []

    def test_duplicates(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(1, 3, 3, 2, 4)})

        assert _ids(extend(_make_wave_queue('1', '2'))) == ['3', '4']

    def test_played_batch_is_requested_again(self, api: FakeApi, extend: Extend) -> None:
        api.reply(
            TRACKS_PATH,
            {'batchId': 'batch-1', 'sequence': make_sequence(1, 2)},
            {'batchId': 'batch-2', 'sequence': make_sequence(2, 5)},
        )

        items = extend(_make_wave_queue('1', '2', '3'))

        assert [(item.id, item.batch_id) for item in items] == [('5', 'batch-2')]
        assert [call.body['queue'] for call in api.calls] == [
            ['1:500', '2:500', '3:500'],
            ['3:500', '1:500', '2:500'],
        ]

    def test_played_tracks_are_used_when_there_are_no_new(self, api: FakeApi, extend: Extend) -> None:
        api.reply(
            TRACKS_PATH,
            {'batchId': 'batch-1', 'sequence': make_sequence(1)},
            {'batchId': 'batch-2', 'sequence': make_sequence(3, 2, 1)},
        )

        items = extend(_make_wave_queue('1', '2', '3'))

        assert [(item.id, item.batch_id) for item in items] == [('1', 'batch-1'), ('2', 'batch-2')]
        assert len(api.calls) == 3

    def test_error_after_played_batch(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(1)}, NetworkError('fake'))

        with pytest.raises(NetworkError):
            _ = extend(_make_wave_queue('1', '2'))

    @pytest.mark.parametrize(('track_id', 'expected'), [(1, []), (5, ['5'])])
    def test_terminated_wave(
        self,
        api: FakeApi,
        extend: Extend,
        caplog: pytest.LogCaptureFixture,
        track_id: int,
        expected: List[str],
    ) -> None:
        caplog.set_level('INFO', logger='yandex_music.ynison')
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(track_id), 'terminated': True})

        assert _ids(extend(_make_wave_queue('1', '2'))) == expected
        assert len(api.calls) == 1
        assert 'сервер завершил волну' in caplog.text

    @pytest.mark.parametrize('sequence', [None, [], [{'type': 'ad', 'liked': False}]])
    def test_empty_batch(self, api: FakeApi, extend: Extend, sequence: JSONType) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': sequence})

        assert len(extend(_make_wave_queue('1'))) == 0

    def test_only_last_track(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(1)})

        assert _ids(extend(_make_wave_queue('1'))) == ['1']

    def test_unknown_session(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'unknownSession': True, 'sequence': []})

        with pytest.raises(YnisonError, match='не знает сессию'):
            _ = extend(_make_wave_queue('1'))

    def test_network_error(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, NetworkError('fake'))

        with pytest.raises(NetworkError):
            _ = extend(_make_wave_queue('1'))

    def test_history_is_limited(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': []})
        uploaded = '00000000-0000-4000-8000-000000000000'

        _ = extend(_make_wave_queue(*(str(number) for number in range(1, 151)), uploaded))

        assert api.calls[0].body['queue'] == [f'{number}:500' for number in range(51, 151)]

    def test_album_continued_by_wave(self, api: FakeApi, extend: Extend) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(3)})
        queue = Queue.from_items(
            [QueueItem('1')], source=Source.album('500'), wave=WaveSession('fake-session', ('album:500',))
        )

        assert [item.source for item in extend(queue)] == [Source.wave(['album:500'])]


class TestWaveInSession:
    """Продолжение волны в автомате плеера: очередь меняет только он."""

    @pytest.fixture
    def harness(self) -> SessionHarness:
        harness = SessionHarness(has_queue_provider=True)
        harness.become_active()
        _ = harness.run(harness.session.execute(PlayQueueCommand(_make_wave_queue('1'))))

        return harness

    def test_end_of_queue(self, api: FakeApi, extend: Extend, harness: SessionHarness) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(2, 3)})
        requested = harness.output.extend
        assert requested is not None

        _ = harness.run(harness.session.extend_queue(requested, extend(requested)))
        _ = harness.run(harness.session.report_finished())

        queue = harness.session.state.queue
        assert _ids(queue.items) == ['1', '2']
        assert (queue.current_index, queue.live_index) == (1, 1)
        assert queue.wave is not None
        assert _ids(queue.wave.recommended) == ['3']

    def test_empty_batch_finishes_queue(self, api: FakeApi, extend: Extend, harness: SessionHarness) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': []})
        requested = harness.output.extend
        assert requested is not None
        _ = harness.run(harness.session.report_finished())

        _ = harness.run(harness.session.extend_queue(requested, extend(requested)))

        assert harness.session.state.status.paused
        assert _ids(harness.session.state.queue.items) == ['1']

    def test_queue_changed_during_request(self, api: FakeApi, extend: Extend, harness: SessionHarness) -> None:
        api.reply(TRACKS_PATH, {'batchId': 'batch-1', 'sequence': make_sequence(2)})
        requested = harness.output.extend
        assert requested is not None
        items = extend(requested)
        _ = harness.run(harness.session.execute(PlayQueueCommand(_make_wave_queue('7'))))

        _ = harness.run(harness.session.extend_queue(requested, items))

        queue = harness.session.state.queue
        assert _ids(queue.items) == ['7']
        assert queue.wave is not None
        assert queue.wave.recommended == ()
