from dataclasses import replace
from typing import Callable, Dict, Tuple

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonError, YnisonUnsupportedError
from yandex_music.ynison import YnisonClient
from yandex_music.ynison._core.commands import PauseCommand
from yandex_music.ynison._protocol.interception import Interception
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import (
    Analytics,
    Capability,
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
    WaveSession,
)

from .ynison_fake_server import CLIENT_DEVICE_ID, make_playing_status, make_queue, make_state

NOW_MS = 1_000_000
ITEM_EDITS: Dict[str, Callable[[QueueItem], QueueItem]] = {
    'title': lambda item: replace(item, title='New'),
    'coverUrlOptional': lambda item: replace(item, cover_url='new/cover'),
    'albumIdOptional': lambda item: replace(item, album_id='7'),
    'playableType': lambda item: replace(item, type=ItemType.LOCAL_TRACK),
}


@pytest.fixture
def adapter() -> V1Adapter:
    return V1Adapter()


def round_trip(adapter: V1Adapter, queue: Queue) -> Queue:
    version = adapter.new_version('fake-device', NOW_MS)
    state = PlaybackState(
        queue=replace(queue, version=version),
        status=PlaybackStatus(position_ms=5, duration_ms=10, version=version),
    )
    payload = adapter.encode_state(state, NOW_MS, Interception.NONE)
    request = ynison_state.PutYnisonStateRequest().from_dict(payload)
    response = ynison_state.PutYnisonStateResponse(player_state=request.update_player_state.player_state)
    update = adapter.decode(dict(response.to_dict()), NOW_MS)

    assert update.queue is not None
    assert update.queue.version == version
    assert update.status is not None
    assert update.status.version == version
    return update.queue


ITEMS: Tuple[QueueItem, ...] = (
    QueueItem(id='1', album_id='11', title='One', batch_id='fake-batch', analytics=Analytics(from_='fake-from')),
    QueueItem(id='2', source=Source.artist('5')),
    QueueItem(id='3', source=Source.similar_tracks('7', 'Seven')),
    QueueItem(id='4', type=ItemType.LOCAL_TRACK),
)


class TestRoundTrip:
    @pytest.mark.parametrize(
        'queue',
        [
            Queue(),
            Queue.from_items(ITEMS),
            Queue.from_items(ITEMS[:3], source=Source.album('9'), current_index=2, repeat_mode=RepeatMode.ALL),
            replace(Queue.from_items(ITEMS[:3], source=Source.playlist('fake:3')), shuffle=(2, 0, 1)),
            Queue.from_items(
                ITEMS,
                current_index=1,
                wave=WaveSession('fake-session', ('fake:seed',), (QueueItem(id='8'), QueueItem(id='9'))),
            ),
        ],
        ids=['empty', 'plain', 'album', 'shuffled', 'wave'],
    )
    def test_queue(self, adapter: V1Adapter, queue: Queue) -> None:
        assert round_trip(adapter, queue) == queue

    def test_wave_preview_is_appended_for_official_clients(self, adapter: V1Adapter) -> None:
        wave = WaveSession('fake-session', recommended=(QueueItem(id='8'),))
        queue = replace(Queue.from_items(ITEMS, wave=wave), shuffle=(3, 1, 0, 2))
        payload = adapter.encode_state(PlaybackState(queue=queue), NOW_MS, Interception.NONE)
        message = ynison_state.PutYnisonStateRequest().from_dict(payload).update_player_state.player_state.player_queue

        assert [item.playable_id for item in message.playable_list] == ['1', '2', '3', '4', '8']
        assert message.shuffle_optional.playable_indices == [3, 1, 0, 2, 4]


class TestDecode:
    def test_untouched_queue_is_returned_as_is(self, adapter: V1Adapter) -> None:
        data: Dict[str, object] = dict(make_state(queue=make_queue(3, 1, [2, 1, 0])).to_dict())
        update = adapter.decode(data, NOW_MS)
        assert update.queue is not None
        payload = adapter.encode_state(PlaybackState(queue=update.queue), NOW_MS, Interception.NONE)
        encoded = ynison_state.PutYnisonStateRequest().from_dict(payload).update_player_state.player_state.player_queue

        assert encoded.to_dict() == make_queue(3, 1, [2, 1, 0]).to_dict()

    @pytest.mark.parametrize('names', [('playerState', 'playerQueue'), ('player_state', 'player_queue')])
    def test_repeated_queue_is_not_decoded_again(self, adapter: V1Adapter, names: Tuple[str, str]) -> None:
        def make_frame(current: int) -> Dict[str, object]:
            return {names[0]: {names[1]: make_queue(3, current).to_dict()}}

        first = adapter.decode(make_frame(1), NOW_MS).queue
        assert first is not None
        assert isinstance(first.raw, ynison_state.PlayerQueue)
        first.raw.current_playable_index = 2
        repeated = adapter.decode(make_frame(1), NOW_MS).queue
        changed = adapter.decode(make_frame(0), NOW_MS).queue

        assert repeated == first
        assert repeated is not None
        assert repeated.items is first.items
        assert isinstance(repeated.raw, ynison_state.PlayerQueue)
        assert repeated.raw.current_playable_index == 1
        assert changed is not None
        assert changed.current_index == 0

    def test_position_is_moved_to_receive_time(self, adapter: V1Adapter) -> None:
        status = make_playing_status(progress_ms=1000, paused=False, playback_speed=2.0, timestamp_ms=5000)
        response = make_state(seq=8000, status=status)
        update = adapter.decode(dict(response.to_dict()), NOW_MS)

        assert update.status is not None
        assert update.status.position_ms == 7000
        assert update.status.timestamp_ms == NOW_MS

    def test_wrong_shuffle_is_ignored(self, adapter: V1Adapter) -> None:
        update = adapter.decode(dict(make_state(queue=make_queue(3, 0, [0, 0, 1])).to_dict()), NOW_MS)

        assert update.queue is not None
        assert update.queue.shuffle is None

    def test_unknown_values_do_not_fail(self, adapter: V1Adapter) -> None:
        data: Dict[str, object] = {
            'playerState': {'playerQueue': {'entityType': 'FUTURE', 'playableList': [{'playableType': 'FUTURE'}]}},
            'devices': [{'info': {'deviceId': 'fake', 'type': 'FUTURE'}}],
        }
        update = adapter.decode(data, NOW_MS)

        assert update.queue is not None
        assert update.queue.items[0].type is ItemType.UNSPECIFIED
        assert update.devices is not None

    def test_broken_frame(self, adapter: V1Adapter) -> None:
        with pytest.raises(YnisonError):
            _ = adapter.decode({'playerState': 'fake'}, NOW_MS)

    def test_generative_queue(self, adapter: V1Adapter) -> None:
        queue = ynison_state.PlayerQueue(
            entity_type=ynison_state.PlayerQueueEntityType.GENERATIVE,
            entity_id='fake-station',
            playable_list=[ynison_state.Playable(playable_id='stream')],
        )
        update = adapter.decode(dict(make_state(queue=queue).to_dict()), NOW_MS)

        assert update.queue is not None
        assert update.queue.type is QueueType.GENERATIVE
        assert update.queue.id == 'fake-station'

    def test_source_context(self, adapter: V1Adapter) -> None:
        source = Source(type=SourceType.ALBUM, id='3', context=SourceContext.SEARCH)
        queue = round_trip(adapter, Queue.from_items((QueueItem(id='1', source=source),)))

        assert queue.items[0].source == source


class TestEncode:
    @pytest.mark.parametrize(
        ('name', 'expected'),
        [
            ('title', 'New'),
            ('coverUrlOptional', 'new/cover'),
            ('albumIdOptional', '7'),
            ('playableType', 'LOCAL_TRACK'),
        ],
    )
    def test_edited_item_keeps_unknown_fields(self, adapter: V1Adapter, name: str, expected: str) -> None:
        data: Dict[str, object] = dict(make_state().to_dict())
        message = ynison_state.PutYnisonStateResponse().from_dict(data)
        first = message.player_state.player_queue.playable_list[0]
        message.player_state.player_queue.playable_list[0] = first.from_dict({'newField': 'kept'})
        queue = adapter.decode(dict(message.to_dict()), NOW_MS).queue
        assert queue is not None

        items = (ITEM_EDITS[name](queue.items[0]), *queue.items[1:])
        payload = adapter.encode_state(PlaybackState(queue=replace(queue, items=items)), NOW_MS, Interception.NONE)
        request = ynison_state.PutYnisonStateRequest().from_dict(payload)
        encoded = request.update_player_state.player_state.player_queue.playable_list

        assert encoded[0].to_dict()[name] == expected
        assert encoded[0].to_dict()['newField'] == 'kept'
        assert encoded[1].to_dict() == message.player_state.player_queue.playable_list[1].to_dict()

    def test_remote_connects_like_before(self) -> None:
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)
        payload = ynison_state.PutYnisonStateRequest().from_dict(client._session.connect()[0])
        expected = client._full_state_request()

        for request in (payload, expected):
            request.rid = ''
            state = request.update_full_state.player_state
            state.status.version = state.player_queue.version = ynison_state.UpdateVersion()
        assert payload.to_dict() == expected.to_dict()

    def test_reset_of_active_device_is_not_lost(self, adapter: V1Adapter) -> None:
        assert adapter.encode_active_device(None, NOW_MS)['updateActiveDevice'] == {}

    def test_commands_are_not_forwarded(self, adapter: V1Adapter) -> None:
        with pytest.raises(YnisonUnsupportedError):
            _ = adapter.encode_command(PauseCommand(), '')

    def test_capabilities(self, adapter: V1Adapter) -> None:
        assert Capability.EDIT_QUEUE in adapter.capabilities
        assert Capability.SPECTATOR not in adapter.capabilities
