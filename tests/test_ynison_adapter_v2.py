from dataclasses import replace
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonError, YnisonUnsupportedError
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    CommandContext,
    MoveItemCommand,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    PreviousTrackCommand,
    RemoveItemsCommand,
    SeekCommand,
    SetRepeatCommand,
    SetShuffleCommand,
    SetSpeedCommand,
    StartCommand,
)
from yandex_music.ynison._protocol.device_snapshot import DeviceSnapshot
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison._protocol.v2 import V2Adapter
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import (
    Analytics,
    Capability,
    ConnectionType,
    DeviceProfile,
    DeviceType,
    ItemType,
    PlaybackState,
    PlaybackStatus,
    Queue,
    QueueItem,
    QueueType,
    RepeatMode,
    Source,
    SourceContext,
    SourceType,
    StartOptions,
    StateVersion,
    WaveSession,
)

from .ynison_fake_server_v2 import find_state_problems, validate_request
from .ynison_session_harness import make_rng

NOW_MS = 1_000_000
ANALYTICS = Analytics('fake-from', 'fake-navigation', 'fake-action')
ITEMS: Tuple[QueueItem, ...] = (
    QueueItem(id='1', album_id='11', batch_id='fake-batch', analytics=ANALYTICS),
    QueueItem(id='2', source=Source.artist('5')),
    QueueItem(id='3', source=Source.similar_tracks('7', 'Seven')),
    QueueItem(id='1', source=Source(type=SourceType.WAVE, seeds=('fake:seed',), is_offline=True)),
    QueueItem(id='5', source=Source(context=SourceContext.SEARCH)),
    QueueItem(id='6', source=Source.playlist('fake', 'fake-filter')),
)


@pytest.fixture
def adapter() -> V2Adapter:
    return V2Adapter()


def parse(payload: Dict[str, object]) -> v2.PutYnisonStateRequest:
    return v2.PutYnisonStateRequest.from_dict(payload)


def respond(adapter: V2Adapter, response: v2.PutYnisonStateResponse) -> ServerUpdate:
    return adapter.decode(dict(response.to_dict()), NOW_MS)


def encode_state(adapter: V2Adapter, state: PlaybackState) -> v2.PlayerState:
    command = parse(adapter.encode_state(state, NOW_MS, Interception.NONE)).player_state_command
    assert command is not None
    assert command.update_state is not None
    return command.update_state


def round_trip(adapter: V2Adapter, queue: Queue) -> Queue:
    version = adapter.new_version('fake-device', NOW_MS)
    state = PlaybackState(
        queue=replace(queue, version=version),
        status=PlaybackStatus(position_ms=5, duration_ms=10, version=version),
    )
    request = parse(adapter.encode_state(state, NOW_MS, Interception.NONE))
    update = respond(adapter, v2.PutYnisonStateResponse(forwarded_player_state_command=request.player_state_command))

    assert update.queue is not None
    assert update.queue.version.id == version.id
    assert update.status is not None
    assert update.status.version.id == version.id
    return update.queue


def make_full_state(
    status: Optional[v2.PlayingStatus] = None,
    queue: Optional[v2.PlayerQueue] = None,
    action_ms: int = NOW_MS,
    active_device_id: Optional[str] = 'fake-player',
) -> v2.PutYnisonStateResponse:
    state = v2.PlayerState(
        playing_status=status if status is not None else v2.PlayingStatus(paused=True, playback_speed=1.0),
        queue=queue if queue is not None else v2.PlayerQueue(empty_queue=v2.EmptyQueue()),
        options=v2.PlayerOptions(),
        fallback_meta=v2.FallbackPlayableMeta(),
    )
    snapshot = v2.PlayerStateSnapshot(
        state=state, version=v2.PlayerStateVersion(revision='fake-revision', action_timestamp_ms=action_ms)
    )
    return v2.PutYnisonStateResponse(
        full_state=v2.FullState(player_state=snapshot, devices=[], active_device_id=active_device_id)
    )


class TestQueueRoundTrip:
    @pytest.mark.parametrize(
        'queue',
        [
            Queue(),
            Queue.from_items(ITEMS, repeat_mode=RepeatMode.ONE),
            replace(Queue.from_items(ITEMS, current_index=2), shuffle=(5, 0, 1, 2, 3, 4)),
            Queue.from_items((QueueItem(id='1'), QueueItem(id='2')), source=Source.album('9')),
            replace(
                Queue.from_items(
                    ITEMS,
                    source=Source.wave(('fake:seed',)),
                    current_index=1,
                    wave=WaveSession('fake-session', ('fake:seed',), (QueueItem(id='8', batch_id='fake-batch'),)),
                ),
                live_index=3,
            ),
            Queue(
                type=QueueType.GENERATIVE,
                items=(QueueItem(id='fake-stream', type=ItemType.INFINITE, analytics=ANALYTICS),),
                current_index=0,
                live_index=1,
                id='fake-station',
                source=Source.generative('fake-station'),
            ),
            Queue(
                type=QueueType.FM_RADIO,
                items=(QueueItem(id='fake-stream', type=ItemType.INFINITE),),
                current_index=0,
                live_index=1,
                id='fake-radio',
                source=Source.fm_radio('fake-radio'),
            ),
            Queue(
                type=QueueType.VIDEO_CLIPS,
                items=(
                    QueueItem(id='c1', type=ItemType.VIDEO_CLIP, analytics=ANALYTICS),
                    QueueItem(id='c2', type=ItemType.VIDEO_CLIP),
                ),
                current_index=1,
                live_index=2,
                id='default',
                source=Source.video_clips(),
                analytics=ANALYTICS,
            ),
        ],
        ids=['empty', 'tracks', 'shuffled', 'album', 'wave', 'generative', 'fm_radio', 'clips'],
    )
    def test_queue(self, adapter: V2Adapter, queue: Queue) -> None:
        assert round_trip(adapter, queue) == queue

    def test_title_is_sent_only_for_current_item(self, adapter: V2Adapter) -> None:
        items = (QueueItem(id='1', title='One'), QueueItem(id='2', title='Two', cover_url='fake-cover'))
        queue = round_trip(adapter, Queue.from_items(items, current_index=1))

        assert [item.title for item in queue.items] == ['', 'Two']
        assert queue.items[1].cover_url == 'fake-cover'

    def test_local_tracks_are_sent_as_empty_queue(self, adapter: V2Adapter) -> None:
        item = QueueItem(id='fake-local', type=ItemType.LOCAL_TRACK, title='Local')
        state = PlaybackState(queue=Queue(type=QueueType.LOCAL_TRACKS, items=(item,), current_index=0, live_index=1))
        message = encode_state(adapter, state)

        assert message.queue is not None
        assert message.queue.type == v2.EmptyQueue()
        assert message.fallback_meta is not None
        assert message.fallback_meta.title == 'Local'

    def test_wave_invariants(self, adapter: V2Adapter) -> None:
        plain = encode_state(adapter, PlaybackState(queue=Queue.from_items(ITEMS)))
        wave = WaveSession('fake-session', recommended=(QueueItem(id='8'), QueueItem(id='9', batch_id='fake')))
        waved = encode_state(adapter, PlaybackState(queue=Queue.from_items(ITEMS, wave=wave)))

        assert plain.queue is not None
        assert plain.queue.wave_queue is not None
        assert plain.queue.wave_queue.live_playable_index == len(ITEMS)
        assert waved.queue is not None
        assert waved.queue.wave_queue is not None
        assert waved.queue.wave_queue.live_playable_index == 0
        assert waved.queue.wave_queue.wave_entity is not None
        assert waved.queue.wave_queue.wave_entity.next_recommended_playable is None

    def test_every_track_has_source(self, adapter: V2Adapter) -> None:
        message = encode_state(adapter, PlaybackState(queue=Queue.from_items(ITEMS)))
        assert message.queue is not None
        assert message.queue.wave_queue is not None
        keys = {entry.key for entry in message.queue.wave_queue.track_sources}

        assert {playable.track_source_key for playable in message.queue.wave_queue.playable_list} == keys
        assert len(message.queue.wave_queue.track_sources) == len(keys) == len(ITEMS)


def make_raw_source() -> Dict[str, object]:
    return {
        'phonoteka_source': {
            'album': {'id': '9', 'type': 'ALBUM_TYPE_PODCAST'},
            'entity_context': 'FUTURE',
        },
        'analytics_context': {'from': 'fake-from'},
    }


def make_raw_queue() -> Dict[str, object]:
    return {
        'wave_queue': {
            'current_playable_index': 0,
            'live_playable_index': 2,
            'playable_list': [
                {'track': {'id': '1', 'future': 1}, 'track_source_key': 7, 'future': 2},
                {'track': {'id': '2'}, 'track_source_key': 7},
            ],
            'track_sources': [{'key': 7, 'track_source': make_raw_source()}],
            'future': 3,
        },
        'analytics_context': {'from': 'fake-from', 'future': 4},
    }


class TestUnknownValues:
    def decode_state(self, adapter: V2Adapter) -> PlaybackState:
        data: Dict[str, object] = {
            'full_state': {
                'player_state': {
                    'state': {
                        'playing_status': {'progress_ms': '5', 'duration_ms': '10', 'future': 5},
                        'queue': make_raw_queue(),
                        'options': {'repeat_mode': 'FUTURE', 'future': 6},
                        'fallback_meta': {'title': 'One', 'future': 7},
                        'future': 8,
                    }
                }
            }
        }
        update = adapter.decode(data, NOW_MS)
        assert update.queue is not None
        assert update.status is not None
        return PlaybackState(queue=update.queue, status=update.status, raw=update.player_message)

    def test_untouched_queue_is_returned_as_is(self, adapter: V2Adapter) -> None:
        message = encode_state(adapter, self.decode_state(adapter))
        assert message.queue is not None

        assert message.queue.to_dict() == v2.PlayerQueue.from_dict(make_raw_queue()).to_dict()
        assert message.options is not None
        assert message.options.to_dict() == {'repeat_mode': 'FUTURE', 'future': 6}
        assert message.fallback_meta is not None
        assert message.fallback_meta.to_dict() == {'title': 'One', 'future': 7}
        assert message.to_dict()['future'] == 8

    def test_unknown_repeat_mode_is_logged(self, adapter: V2Adapter, caplog: pytest.LogCaptureFixture) -> None:
        state = self.decode_state(adapter)

        assert state.queue.repeat_mode is RepeatMode.NONE
        assert 'FUTURE' in caplog.text

    def test_edit_keeps_unknown_fields(self, adapter: V2Adapter) -> None:
        state = self.decode_state(adapter)
        items = (replace(state.queue.items[0], batch_id='fake-batch'), QueueItem(id='3'))
        message = encode_state(adapter, replace(state, queue=replace(state.queue, items=items)))
        assert message.queue is not None
        assert message.queue.wave_queue is not None
        first, second = message.queue.wave_queue.playable_list

        assert first.to_dict()['future'] == 2
        assert first.track is not None
        assert first.track.to_dict() == {'id': '1', 'future': 1}
        assert first.batch_id == 'fake-batch'
        assert second.track_source_key == 8

    def test_item_from_another_queue_gets_its_own_source(self, adapter: V2Adapter) -> None:
        item = self.decode_state(adapter).queue.items[0]
        message = encode_state(adapter, PlaybackState(queue=Queue.from_items((item,))))
        assert message.queue is not None
        assert message.queue.wave_queue is not None
        entry = message.queue.wave_queue.track_sources[0]

        assert entry.key == message.queue.wave_queue.playable_list[0].track_source_key
        assert entry.track_source is not None
        assert entry.track_source.phonoteka_source is not None
        assert entry.track_source.to_dict() == make_raw_source()

    def test_unknown_device_type(self, adapter: V2Adapter) -> None:
        data: Dict[str, object] = {
            'device_states_update': {'devices': [{'info': {'device_id': 'fake', 'type': 'FUTURE'}}]}
        }
        update = adapter.decode(data, NOW_MS)

        assert update.devices is not None
        assert update.devices[0].type is DeviceType.UNSPECIFIED

    @pytest.mark.parametrize('data', [{}, {'future': {}}])
    def test_unknown_event(self, adapter: V2Adapter, data: Dict[str, object]) -> None:
        update = adapter.decode(data, NOW_MS)

        assert replace(update, message=None) == ServerUpdate()

    def test_broken_frame(self, adapter: V2Adapter) -> None:
        with pytest.raises(YnisonError):
            _ = adapter.decode({'full_state': 'fake'}, NOW_MS)


def make_state(adapter: V2Adapter, player_state: Dict[str, object]) -> PlaybackState:
    data: Dict[str, object] = {'full_state': {'player_state': {'state': player_state}}}
    update = adapter.decode(data, NOW_MS)
    assert update.queue is not None
    status = update.status if update.status is not None else PlaybackStatus()

    return PlaybackState(queue=update.queue, status=status, raw=update.player_message)


class TestUnknownQueue:
    PLAYER_STATE: ClassVar[Dict[str, object]] = {
        'playing_status': {'progress_ms': '5', 'duration_ms': '10', 'paused': True, 'playback_speed': 1.0},
        'queue': {'podcast_queue': {'id': 'fake'}, 'analytics_context': {'from': 'fake-from'}},
        'options': {'repeat_mode': 'REPEAT_MODE_ALL', 'shuffle': {'playable_indices': [1, 0]}},
        'fallback_meta': {'title': 'Fake', 'cover_url': 'fake-cover'},
    }

    def test_returned_as_is(self, adapter: V2Adapter) -> None:
        state = make_state(adapter, self.PLAYER_STATE)

        assert state.queue.type is QueueType.UNKNOWN
        assert encode_state(adapter, state).to_dict() == self.PLAYER_STATE

    @pytest.mark.parametrize(
        'command', [AddTracksCommand((QueueItem(id='1'),)), MoveItemCommand(0, 1), RemoveItemsCommand((0,))], ids=repr
    )
    def test_not_editable(self, adapter: V2Adapter, command: Command) -> None:
        context = CommandContext(now_ms=NOW_MS, previous_threshold_ms=0, rng=make_rng(1), new_id=lambda: 'fake-id')

        with pytest.raises(YnisonUnsupportedError):
            _ = command.apply(make_state(adapter, self.PLAYER_STATE), context)

    def test_replaced_with_single_branch(self, adapter: V2Adapter) -> None:
        state = make_state(adapter, self.PLAYER_STATE)
        queue = replace(Queue.from_items((QueueItem(id='1'),)), raw=state.queue.raw)
        message = encode_state(adapter, replace(state, queue=queue))
        assert message.queue is not None

        assert set(message.queue.to_dict()) == {'wave_queue', 'analytics_context'}
        assert find_state_problems(message) == []

    def test_empty_queue_is_known(self, adapter: V2Adapter) -> None:
        state = make_state(adapter, {'queue': {'empty_queue': {}, 'future': 1}})

        assert state.queue.type is QueueType.EMPTY


class TestSources:
    def encode_added(self, adapter: V2Adapter, state: PlaybackState, *items: QueueItem) -> v2.WaveQueue:
        queue = queue_ops.insert(state.queue, items)
        message = encode_state(adapter, replace(state, queue=queue))
        assert message.queue is not None
        assert message.queue.wave_queue is not None

        return message.queue.wave_queue

    def decode_added(self, adapter: V2Adapter, source: Dict[str, object]) -> QueueItem:
        data: Dict[str, object] = {
            'forwarded_player_command': {'add_tracks_to_queue': {'tracks': [{'id': '5'}], 'track_source': source}}
        }
        command = adapter.decode(data, NOW_MS).command
        assert isinstance(command, AddTracksCommand)

        return command.items[0].with_source(command.source)

    @pytest.mark.parametrize(
        'source',
        [
            {
                'phonoteka_source': {'album': {'id': '9', 'type': 'ALBUM_TYPE_PODCAST'}},
                'analytics_context': {'from': 'a'},
            },
            make_raw_source(),
            {'radio_source': {'id': 'fake'}, 'analytics_context': {'from': 'a'}},
            {'phonoteka_source': {'label': {'id': 'fake'}}},
        ],
        ids=['album_type', 'context', 'source', 'entity'],
    )
    def test_added_source_is_not_changed(self, adapter: V2Adapter, source: Dict[str, object]) -> None:
        item = self.decode_added(adapter, source)
        message = self.encode_added(adapter, PlaybackState(queue=Queue.from_items((QueueItem(id='1'),))), item, item)

        key = message.playable_list[1].track_source_key
        entries = [entry for entry in message.track_sources if entry.key == key]
        assert message.playable_list[2].track_source_key == key
        assert len(message.track_sources) == 2
        assert entries == [v2.TrackSourceWithKey(key=key, track_source=v2.TrackSource.from_dict(source))]

    def test_unknown_source_is_not_mixed_with_known(self, adapter: V2Adapter) -> None:
        album = {'album': {'id': '9'}, 'entity_context': 'BASED_ON_ENTITY_BY_DEFAULT'}
        sources: List[Dict[str, object]] = [
            {'key': 1, 'track_source': {'phonoteka_source': album}},
            {'key': 2, 'track_source': {'phonoteka_source': {**album, 'entity_context': 'FUTURE'}}},
            {'key': 3, 'track_source': {'radio_source': {'id': 'fake'}}},
        ]
        tracks = [{'track': {'id': str(key)}, 'track_source_key': key} for key in (1, 2, 3)]
        wave_queue = {'live_playable_index': 3, 'playable_list': tracks, 'track_sources': sources}
        state = make_state(adapter, {'queue': {'wave_queue': wave_queue}})
        message = self.encode_added(adapter, state, QueueItem(id='4', source=Source.album('9')), QueueItem(id='5'))

        assert [item.track_source_key for item in message.playable_list] == [1, 2, 3, 1, 4]
        assert [entry.to_dict() for entry in message.track_sources[:3]] == [
            v2.TrackSourceWithKey.from_dict(source).to_dict() for source in sources
        ]

    def test_changed_source_does_not_keep_raw(self, adapter: V2Adapter) -> None:
        source = self.decode_added(adapter, make_raw_source()).source
        assert source is not None
        message = self.encode_added(adapter, PlaybackState(), QueueItem(id='1', source=replace(source, id='10')))
        track_source = message.track_sources[0].track_source
        assert track_source is not None
        assert track_source.phonoteka_source is not None

        assert track_source.phonoteka_source.album == v2.Album(id='10')

    def test_started_album_keeps_type(self, adapter: V2Adapter) -> None:
        album = v2.Album(id='9', type=v2.AlbumType.ALBUM_TYPE_AUDIOBOOK)
        request = v2.PerformPlaybackRequestCommand(play_album=v2.PlayAlbumRequest(album=album))
        update = respond(
            adapter,
            v2.PutYnisonStateResponse(forwarded_player_command=v2.PlayerCommand(perform_playback_request=request)),
        )
        assert isinstance(update.command, StartCommand)
        message = self.encode_added(adapter, PlaybackState(), QueueItem(id='1', source=update.command.source))
        track_source = message.track_sources[0].track_source
        assert track_source is not None
        assert track_source.phonoteka_source is not None

        assert track_source.phonoteka_source.album == album


class TestFallbackMeta:
    def test_known_title_of_next_item(self, adapter: V2Adapter) -> None:
        items = (QueueItem(id='1', title='One'), QueueItem(id='2', title='Two', cover_url='fake-cover'))
        message = encode_state(adapter, PlaybackState(queue=Queue.from_items(items, current_index=1)))

        assert message.fallback_meta == v2.FallbackPlayableMeta(title='Two', cover_url='fake-cover')

    def test_unknown_title_does_not_keep_previous_one(self, adapter: V2Adapter) -> None:
        state = make_state(
            adapter, {'queue': make_raw_queue(), 'fallback_meta': {'title': 'One', 'cover_url': 'fake', 'future': 1}}
        )
        message = encode_state(adapter, replace(state, queue=replace(state.queue, current_index=1)))

        assert message.fallback_meta == v2.FallbackPlayableMeta()


def test_wave_without_played_tracks_keeps_preview(adapter: V2Adapter) -> None:
    no_values: List[object] = []
    wave_queue: Dict[str, object] = {
        'current_playable_index': 0,
        'live_playable_index': 0,
        'playable_list': no_values,
        'wave_entity': {
            'session_id': 'fake-session',
            'seeds': ['fake:seed'],
            'next_recommended_playable': {'track': {'id': '7'}, 'batch_id': 'fake-batch', 'track_source_key': 1},
        },
        'track_sources': [
            {'key': 1, 'track_source': {'wave_source': {'source_type': 'ONLINE_BY_DEFAULT', 'seeds': no_values}}}
        ],
    }
    message = encode_state(adapter, make_state(adapter, {'queue': {'wave_queue': wave_queue}}))
    assert message.queue is not None
    assert message.queue.wave_queue is not None

    assert message.queue.wave_queue.to_dict() == wave_queue


class TestDecode:
    def test_full_state_position_is_moved_to_receive_time(self, adapter: V2Adapter) -> None:
        status = v2.PlayingStatus(progress_ms=1000, duration_ms=200000, playback_speed=2.0)
        update = respond(adapter, make_full_state(status, action_ms=NOW_MS - 3000))

        assert update.status is not None
        assert update.status.position_ms == 7000
        assert update.status.timestamp_ms == NOW_MS
        assert update.status.version == StateVersion('fake-revision', timestamp_ms=NOW_MS - 3000)

    def test_position_without_action_time(self, adapter: V2Adapter) -> None:
        update = respond(adapter, make_full_state(v2.PlayingStatus(progress_ms=1000), action_ms=0))

        assert update.status is not None
        assert update.status.position_ms == 1000
        assert update.status.speed == 1.0

    def test_forwarded_status(self, adapter: V2Adapter) -> None:
        command = v2.PlayerStateCommand(
            update_playing_status=v2.PlayingStatus(progress_ms=1000, playback_speed=1.0),
            version=v2.PlayerStateVersion(revision='fake-revision', action_timestamp_ms=1),
        )
        update = respond(adapter, v2.PutYnisonStateResponse(forwarded_player_state_command=command))

        assert update.status is not None
        assert update.status.position_ms == 1000
        assert update.queue is None
        assert not update.has_active_device

    def test_forwarded_options(self, adapter: V2Adapter) -> None:
        options = v2.PlayerOptions(
            repeat_mode=v2.RepeatMode.REPEAT_MODE_ALL, shuffle=v2.Shuffle(playable_indices=[1, 0])
        )
        command = v2.PlayerStateCommand(update_options=options, version=v2.PlayerStateVersion(revision='fake-revision'))
        update = respond(adapter, v2.PutYnisonStateResponse(forwarded_player_state_command=command))

        assert update.options is not None
        assert update.options.repeat_mode is RepeatMode.ALL
        assert update.options.shuffle == (1, 0)
        assert update.options.version.id == 'fake-revision'

    @pytest.mark.parametrize('active_device_id', [None, ''])
    def test_no_active_device(self, adapter: V2Adapter, active_device_id: Optional[str]) -> None:
        full_state = make_full_state(active_device_id=active_device_id).full_state
        response = v2.PutYnisonStateResponse(active_device_update=v2.ActiveDeviceUpdate(full_state=full_state))
        update = respond(adapter, response)

        assert update.has_active_device
        assert update.active_device_id is None

    def test_partial_devices(self, adapter: V2Adapter) -> None:
        device = v2.Device(
            info=v2.DeviceInfo(device_id='fake', title='Fake', type=v2.DeviceType.IOS),
            capabilities=v2.DeviceCapabilities(can_be_player=True, can_be_volume_controlled=True),
            volume_info=v2.DeviceVolume(volume=0.25),
            is_offline=True,
        )
        response = v2.PutYnisonStateResponse(device_states_update=v2.DeviceStatesUpdate(devices=[device]))
        update = respond(adapter, response)

        assert update.is_partial_devices
        assert not update.has_active_device
        assert update.devices is not None
        assert update.devices[0].type is DeviceType.IOS
        assert update.devices[0].volume == 0.25
        assert update.devices[0].can_be_volume_controlled
        assert update.devices[0].is_offline


class TestCommands:
    @pytest.mark.parametrize(
        'command',
        [
            PlayCommand(),
            PauseCommand(),
            NextTrackCommand(),
            PreviousTrackCommand(force=False),
            PreviousTrackCommand(force=True),
            SeekCommand(42000),
            PlayIndexCommand(2),
            SetRepeatCommand(RepeatMode.ALL),
            SetShuffleCommand(enabled=True),
            SetShuffleCommand(enabled=False),
            SetSpeedCommand(1.5),
            AddTracksCommand((QueueItem(id='1', album_id='2', analytics=ANALYTICS),), 0, Source.album('2')),
            AddTracksCommand((QueueItem(id='1'), QueueItem(id='2'))),
            MoveItemCommand(3, 1),
            RemoveItemsCommand((0, 2)),
            StartCommand(Source(type=SourceType.ALBUM, id='1', analytics=ANALYTICS), StartOptions(3, 5000)),
            StartCommand(Source.playlist('fake', 'fake-filter'), StartOptions(repeat_mode=RepeatMode.ALL)),
            StartCommand(Source.artist('5'), StartOptions(shuffle=True)),
            StartCommand(Source.wave(('fake:seed',)), StartOptions(from_recommendation=True)),
            StartCommand(
                Source.wave(('fake:seed',)),
                StartOptions(1, items=(QueueItem(id='1'), QueueItem(id='2'), QueueItem(id='3')), live_index=2),
            ),
            StartCommand(
                Source.wave(('fake:seed',)), StartOptions(items=(QueueItem(id='1'),), from_recommendation=True)
            ),
            StartCommand(
                Source.wave(('fake:seed',)),
                StartOptions(1, 5000, items=(QueueItem(id='1'), QueueItem(id='2')), recommended=(QueueItem(id='3'),)),
            ),
            StartCommand(
                Source.wave(('fake:seed',)),
                StartOptions(items=(QueueItem(id='1'),), recommended=(QueueItem(id='3'),), from_recommendation=True),
            ),
            StartCommand(Source.generative('fake-stream')),
            StartCommand(Source.fm_radio('fake-radio')),
            StartCommand(
                Source.video_clips('other'), StartOptions(1, items=(QueueItem(id='c', type=ItemType.VIDEO_CLIP),))
            ),
        ],
        ids=repr,
    )
    def test_round_trip(self, adapter: V2Adapter, command: Command) -> None:
        request = parse(adapter.encode_command(command, 'fake-revision'))
        response = v2.PutYnisonStateResponse(forwarded_player_command=request.player_command)
        update = respond(adapter, response)

        assert update.command == command
        assert update.expected_revision == 'fake-revision'

    @pytest.mark.parametrize(
        ('command', 'text'),
        [
            ({'future': {}}, 'future'),
            ({}, 'Неизвестная команда'),
            ({'set_repeat_mode': {'repeat_mode': 'FUTURE'}}, 'FUTURE'),
            ({'set_shuffle_mode': {'shuffle_mode': 'FUTURE'}}, 'FUTURE'),
            ({'perform_playback_request': {'play_future': {}}}, 'perform_playback_request'),
        ],
        ids=['command', 'empty', 'repeat_mode', 'shuffle_mode', 'source'],
    )
    def test_unknown_command_is_reported(
        self, adapter: V2Adapter, caplog: pytest.LogCaptureFixture, command: Dict[str, object], text: str
    ) -> None:
        with pytest.raises(YnisonUnsupportedError, match=text):
            _ = adapter.decode({'forwarded_player_command': {**command, 'expected_revision': 'fake'}}, NOW_MS)

        assert text in caplog.text

    @pytest.mark.parametrize(
        'request_data',
        [
            {
                'play_album': {
                    'album': {'id': '1'},
                    'start_options': {'repeat_mode': 'FUTURE_A', 'shuffle_mode': 'FUTURE_B'},
                }
            },
            {'play_wave': {'seeds': ['fake:seed'], 'repeat_mode': 'FUTURE_A', 'shuffle_mode': 'FUTURE_B'}},
        ],
        ids=['album', 'wave'],
    )
    def test_start_with_unknown_modes_is_logged(
        self, adapter: V2Adapter, caplog: pytest.LogCaptureFixture, request_data: Dict[str, object]
    ) -> None:
        data: Dict[str, object] = {'forwarded_player_command': {'perform_playback_request': request_data}}
        command = adapter.decode(data, NOW_MS).command

        assert isinstance(command, StartCommand)
        assert command.options.repeat_mode is RepeatMode.NONE
        assert not command.options.shuffle
        assert 'FUTURE_A' in caplog.text
        assert 'FUTURE_B' in caplog.text

    @pytest.mark.parametrize(
        'options',
        [
            StartOptions(),
            StartOptions(items=(QueueItem(id='1'),), recommended=(QueueItem(id='2'),)),
            StartOptions(0, items=(QueueItem(id='1'),), from_recommendation=True),
        ],
        ids=['empty', 'recommended', 'explicit'],
    )
    def test_wave_starts_from_recommendation(self, adapter: V2Adapter, options: StartOptions) -> None:
        message = parse(adapter.encode_command(StartCommand(Source.wave(('fake:seed',)), options), '')).player_command
        assert message is not None
        assert message.perform_playback_request is not None
        assert message.perform_playback_request.play_wave is not None

        assert message.perform_playback_request.play_wave.start_type == v2.StartFromRecommendedTrack()

    def test_wave_without_index_starts_from_last_track(self, adapter: V2Adapter) -> None:
        command = StartCommand(Source.wave(('fake:seed',)), StartOptions(items=(QueueItem(id='1'), QueueItem(id='2'))))
        message = parse(adapter.encode_command(command, '')).player_command
        assert message is not None
        assert message.perform_playback_request is not None
        assert message.perform_playback_request.play_wave is not None

        assert message.perform_playback_request.play_wave.start_type == v2.StartFromLastPlayable()

        update = respond(adapter, v2.PutYnisonStateResponse(forwarded_player_command=message))
        assert isinstance(update.command, StartCommand)
        assert update.command.options.index == 1

    def test_removed_indices_are_unique(self, adapter: V2Adapter) -> None:
        message = parse(adapter.encode_command(RemoveItemsCommand((2, 0, 2)), '')).player_command
        assert message is not None

        assert message.command == v2.RemovePlayableFromQueueCommand(indices=[0, 2])

    @pytest.mark.parametrize(
        'command',
        [
            PlayQueueCommand(Queue.from_items(ITEMS)),
            StartCommand(Source.similar_tracks('1')),
            StartCommand(Source()),
            AddTracksCommand(ITEMS),
        ],
        ids=['play_queue', 'similar_tracks', 'unspecified', 'mixed_sources'],
    )
    def test_unsupported(self, adapter: V2Adapter, command: Command) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = adapter.encode_command(command, '')


class TestEncode:
    @pytest.mark.parametrize('paused', [True, False])
    @pytest.mark.parametrize(
        ('status', 'expected'),
        [
            (PlaybackStatus(position_ms=1200), (0, 0)),
            (PlaybackStatus(position_ms=1200, duration_ms=1000), (1000, 1000)),
            (PlaybackStatus(position_ms=-5, duration_ms=1000), (0, 1000)),
            (PlaybackStatus(position_ms=-5, duration_ms=-1), (0, 0)),
            (PlaybackStatus(position_ms=1000, duration_ms=1000), (1000, 1000)),
            (PlaybackStatus(position_ms=10, duration_ms=1000, speed=0.0), (10, 1000)),
        ],
        ids=['unknown_duration', 'after_end', 'negative', 'negative_duration', 'end', 'zero_speed'],
    )
    def test_position_fits_duration(
        self, adapter: V2Adapter, status: PlaybackStatus, expected: Tuple[int, int], paused: bool
    ) -> None:
        status = replace(status, paused=paused, timestamp_ms=NOW_MS)
        state = PlaybackState(queue=Queue.from_items(ITEMS), status=status)
        device = DeviceSnapshot('fake-device', DeviceProfile('Fake'), 0.5, StateVersion(), is_active=True)
        requests = [
            parse(adapter.encode_status(state, NOW_MS)),
            parse(adapter.encode_state(state, NOW_MS, Interception.NONE)),
            parse(adapter.encode_connect(device, state, NOW_MS)),
        ]

        for request in requests:
            validate_request(request)
        command = requests[0].player_state_command
        assert command is not None
        assert command.update_playing_status is not None
        sent = command.update_playing_status
        assert (sent.progress_ms, sent.duration_ms) == expected

    @pytest.mark.parametrize('queue_type', [QueueType.EMPTY, QueueType.LOCAL_TRACKS])
    def test_empty_queue_has_no_position(self, adapter: V2Adapter, queue_type: QueueType) -> None:
        items = ITEMS if queue_type is QueueType.LOCAL_TRACKS else ()
        queue = Queue(type=queue_type, items=items, current_index=0, live_index=len(items), shuffle=(0,))
        state = PlaybackState(queue=queue, status=PlaybackStatus(position_ms=10, duration_ms=100, timestamp_ms=NOW_MS))
        message = encode_state(adapter, state)
        assert message.queue is not None
        assert message.playing_status is not None

        assert message.queue.type == v2.EmptyQueue()
        assert (message.playing_status.progress_ms, message.playing_status.duration_ms) == (0, 0)
        assert find_state_problems(message) == []

    def test_stream_has_no_shuffle(self, adapter: V2Adapter) -> None:
        item = QueueItem(id='fake-stream', type=ItemType.INFINITE)
        queue = Queue(type=QueueType.GENERATIVE, items=(item,), current_index=0, id='fake', shuffle=(0,))
        state = PlaybackState(queue=queue)
        command = parse(adapter.encode_options(state, NOW_MS)).player_state_command
        assert command is not None
        assert command.update_options is not None

        assert command.update_options.shuffle is None
        assert find_state_problems(encode_state(adapter, state)) == []

    def test_negative_seek(self, adapter: V2Adapter) -> None:
        command = parse(adapter.encode_command(SeekCommand(-1), 'fake')).player_command
        assert command is not None

        assert command.seek == v2.SeekCommand(position_ms=0)

    def test_contract(self, adapter: V2Adapter) -> None:
        assert adapter.forwards_commands
        assert adapter.has_shared_version
        assert adapter.needs_activation
        assert not adapter.confirms_volume
        assert set(Capability) - adapter.capabilities == {Capability.PLAY_QUEUE}
        assert adapter.new_version('fake', NOW_MS).id != adapter.new_version('fake', NOW_MS).id

    @pytest.mark.parametrize('connection_type', list(ConnectionType))
    def test_connect_without_state(self, adapter: V2Adapter, connection_type: ConnectionType) -> None:
        profile = DeviceProfile('Fake', type=DeviceType.ANDROID, volume_steps=0, connection_type=connection_type)
        device = DeviceSnapshot('fake-device', profile, 0.5, StateVersion())
        request = parse(adapter.encode_connect(device, None, 0))
        assert request.connect_command is not None
        assert request.connect_command.device_snapshot is not None
        snapshot = request.connect_command.player_state_snapshot
        assert snapshot is not None
        assert snapshot.state is not None
        assert snapshot.version is not None

        assert request.connect_command.device_snapshot.to_dict() == {
            'info': {
                'device_id': 'fake-device',
                'title': 'Fake',
                'type': 'ANDROID',
                'app_name': 'yandex-music',
                'app_version': '',
            },
            'capabilities': {
                'can_be_player': True,
                'can_be_remote_controller': True,
                'can_be_volume_controlled': False,
            },
            'volume_info': {'volume': 0.5},
            'connection_type': connection_type.name,
            'is_currently_active': connection_type is ConnectionType.PRIVATE_GROUP,
        }
        assert snapshot.version.revision != ''
        assert snapshot.version.action_timestamp_ms == 0
        assert snapshot.state.playing_status == v2.PlayingStatus(paused=True, playback_speed=1.0)
        assert snapshot.state.queue is not None
        assert snapshot.state.queue.type == v2.EmptyQueue()
        assert snapshot.state.options == v2.PlayerOptions()
        assert snapshot.state.fallback_meta == v2.FallbackPlayableMeta()

    def test_infinite_queue_has_no_progress(self, adapter: V2Adapter) -> None:
        item = QueueItem(id='fake-stream', type=ItemType.INFINITE)
        state = PlaybackState(
            queue=Queue(type=QueueType.GENERATIVE, items=(item,), current_index=0, id='fake'),
            status=PlaybackStatus(position_ms=5000, duration_ms=9000, paused=False),
        )
        command = parse(adapter.encode_status(state, NOW_MS)).player_state_command
        assert command is not None

        assert command.command == v2.PlayingStatus(playback_speed=1.0)

    def test_options(self, adapter: V2Adapter) -> None:
        queue = replace(Queue.from_items(ITEMS[:2], repeat_mode=RepeatMode.ONE), shuffle=(1, 0))
        state = PlaybackState(queue=queue, status=PlaybackStatus(version=StateVersion('fake-revision')))
        command = parse(adapter.encode_options(state, NOW_MS)).player_state_command
        assert command is not None

        assert command.command == v2.PlayerOptions(
            repeat_mode=v2.RepeatMode.REPEAT_MODE_ONE, shuffle=v2.Shuffle(playable_indices=[1, 0])
        )
        assert command.version == v2.PlayerStateVersion(revision='fake-revision', action_timestamp_ms=NOW_MS)

    def test_interception(self, adapter: V2Adapter) -> None:
        request = parse(adapter.encode_state(PlaybackState(), NOW_MS, Interception.IF_NO_ONE_ACTIVE))

        assert request.activity_interception_type is v2.ActivityInterceptionType.DO_NOT_INTERCEPT_BY_DEFAULT
        assert len(request.rid) > 10
        assert request.target_api_version == v2.ApiVersion(version='0.0.1')

    def test_device_requests(self, adapter: V2Adapter) -> None:
        volume = parse(adapter.encode_volume('fake', 0.25, StateVersion('fake-revision'), NOW_MS))
        active = parse(adapter.encode_active_device('fake', NOW_MS))
        released = parse(adapter.encode_active_device(None, NOW_MS))
        params = parse(adapter.encode_session_params(mute_events_if_passive=True, action_ms=NOW_MS))

        assert volume.command == v2.VolumeCommand(device_id='fake', volume_info=v2.DeviceVolume(volume=0.25))
        assert active.command == v2.ActiveDeviceCommand(device_id='fake')
        assert released.command == v2.ActiveDeviceCommand()
        assert params.command == v2.SessionParamsCommand(mute_events_if_passive=True)
