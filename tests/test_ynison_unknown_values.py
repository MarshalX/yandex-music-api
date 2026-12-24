import asyncio
import json
import threading
from copy import copy, deepcopy
from typing import Dict, Iterator, List

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music import JSONType
from yandex_music.exceptions import YnisonError
from yandex_music.ynison.client import YnisonClient
from yandex_music.ynison.client_async import YnisonClientAsync
from yandex_music.ynison.models.message import UnknownEnumValue
from yandex_music.ynison.models.ynison_state import (
    DeviceType,
    PlayerQueue,
    PlayerQueueEntityContext,
    PlayerQueueQueue,
    PlayerQueueQueueWaveQueue,
    PlayerQueueQueueWaveQueueEntityOptionsAlbumId,
    PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource,
    PlayerQueueQueueWaveQueueEntityOptionsWaveSession,
    PutYnisonStateResponse,
)

from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    FakeYnisonServer,
    make_state,
    send_frames_then_wait,
)

WAIT_TIMEOUT = 5.0


UNKNOWN_QUEUE: Dict[str, JSONType] = {
    'entity_context': 'FAKE_CONTEXT',
    'fake_field': {'fake_key': 1},
    'current_playable_index': 0,
    'playable_list': [
        {'playable_id': '1000', 'playable_type': 'FAKE_TYPE'},
        {'playable_id': '1001', 'playable_type': 'TRACK'},
    ],
}
UNKNOWN_VALUES_FRAME = json.dumps(
    {
        'player_state': {'player_queue': UNKNOWN_QUEUE, 'status': {'paused': True}},
        'devices': [{'info': {'device_id': PLAYER_DEVICE_ID, 'type': 'FAKE_FRIDGE'}}],
        'active_device_id_optional': PLAYER_DEVICE_ID,
        'timestamp_ms': '1',
    }
)
MALFORMED_FRAME = json.dumps({'player_state': {'player_queue': {'playable_list': 100500}}})


def parse(frame: str) -> PutYnisonStateResponse:
    return YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)._parse_state_frame(frame)


def dump_queue(client: YnisonClient) -> Dict[str, object]:
    request = client._build_change_track_request(delta=1)

    return request.update_player_state.player_state.player_queue.to_dict()


@pytest.fixture
def server() -> Iterator[FakeYnisonServer]:
    fake = FakeYnisonServer()
    yield fake
    fake.close()


class TestUnknownValues:
    def test_unknown_enum_falls_back_to_default(self) -> None:
        state = parse(UNKNOWN_VALUES_FRAME)

        queue = state.player_state.player_queue
        assert queue.entity_context == PlayerQueueEntityContext.BASED_ON_ENTITY_BY_DEFAULT
        assert state.devices[0].info.type == DeviceType.UNSPECIFIED
        assert [playable.playable_id for playable in queue.playable_list] == ['1000', '1001']

    def test_malformed_frame_is_ynison_error(self) -> None:
        with pytest.raises(YnisonError):
            _ = parse(MALFORMED_FRAME)

    def test_unknown_values_are_sent_back(self) -> None:
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)
        _ = client._parse_state_frame(UNKNOWN_VALUES_FRAME)

        queue = dump_queue(client)

        assert queue['entity_context'] == 'FAKE_CONTEXT'
        assert queue['fake_field'] == {'fake_key': 1}
        assert queue['playableList'] == [
            {'playableId': '1000', 'playable_type': 'FAKE_TYPE'},
            {'playableId': '1001', 'playableType': 'TRACK'},
        ]
        assert queue['currentPlayableIndex'] == 1

    def test_assigned_value_replaces_unknown(self) -> None:
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)
        state = client._parse_state_frame(UNKNOWN_VALUES_FRAME)
        state.player_state.player_queue.entity_context = PlayerQueueEntityContext.SEARCH

        queue = dump_queue(client)

        assert queue['entityContext'] == 'SEARCH'
        assert 'entity_context' not in queue


class TestClientsSurvive:
    frames = (UNKNOWN_VALUES_FRAME, MALFORMED_FRAME, make_state(seq=2).to_json())

    def test_sync(self, server: FakeYnisonServer) -> None:
        server.state_scripts.append(send_frames_then_wait(*self.frames))
        client = server.patch_client(YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID))
        received: List[int] = []
        errors: List[YnisonError] = []
        done = threading.Event()

        def on_state(state: PutYnisonStateResponse) -> None:
            received.append(state.timestamp_ms)
            if state.timestamp_ms == 2:
                done.set()

        _ = client.on_state(on_state)
        _ = client.on_error(errors.append)

        with client.session():
            assert done.wait(WAIT_TIMEOUT)

        assert received == [1, 2]
        assert len(errors) == 1

    def test_async(self, server: FakeYnisonServer) -> None:
        server.state_scripts.append(send_frames_then_wait(*self.frames))
        received: List[int] = []
        errors: List[YnisonError] = []

        async def run() -> None:
            client = server.patch_client(YnisonClientAsync('fake-token', device_id=CLIENT_DEVICE_ID))
            done = asyncio.Event()

            def on_state(state: PutYnisonStateResponse) -> None:
                received.append(state.timestamp_ms)
                if state.timestamp_ms == 2:
                    done.set()

            _ = client.on_state(on_state)
            _ = client.on_error(errors.append)

            async with client.session():
                _ = await asyncio.wait_for(done.wait(), WAIT_TIMEOUT)

        asyncio.run(run())

        assert received == [1, 2]
        assert len(errors) == 1


class TestTrackSources:
    def test_similar_tracks_round_trip(self) -> None:
        source: Dict[str, JSONType] = {
            'entityContext': 'SIMILAR_TRACKS',
            'sourceTrack': {'id': '100500', 'title': 'Fake Track'},
        }

        parsed = PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource().from_dict(source)

        assert parsed.entity_context == PlayerQueueEntityContext.SIMILAR_TRACKS
        assert parsed.source_track.id == '100500'
        assert parsed.to_dict() == source

    def test_wave_seeds_round_trip(self) -> None:
        source: Dict[str, JSONType] = {'sessionId': 'fake-session', 'seeds': ['fake:seed-1', 'fake:seed-2']}

        assert PlayerQueueQueueWaveQueueEntityOptionsWaveSession().from_dict(source).to_dict() == source

    def test_source_track_is_in_oneof(self) -> None:
        source = PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource().from_dict({'sourceTrack': {'id': '100500'}})

        source.album_id = PlayerQueueQueueWaveQueueEntityOptionsAlbumId(id='12345')

        assert source.to_dict() == {'albumId': {'id': '12345'}}


class TestMessageCopies:
    def test_evolve_rejects_unexpected_field(self) -> None:
        with pytest.raises(TypeError):
            _ = PlayerQueue().evolve(fake_field=1)

    def test_evolve_keeps_original(self) -> None:
        original = PlayerQueue().from_dict(UNKNOWN_QUEUE)

        changed = original.evolve(entity_context=PlayerQueueEntityContext.SEARCH)

        assert original.to_dict()['entity_context'] == 'FAKE_CONTEXT'
        assert changed.to_dict()['entityContext'] == 'SEARCH'

    def test_copy_does_not_share_unknown_values(self) -> None:
        original = PlayerQueue().from_dict(UNKNOWN_QUEUE)

        copy(original).entity_context = PlayerQueueEntityContext.SEARCH

        assert original.to_dict()['entity_context'] == 'FAKE_CONTEXT'

    def test_oneof_assignment_drops_unknown_variant(self) -> None:
        queue = PlayerQueueQueue().from_dict({'fakeQueue': {'id': '100500'}})

        queue.wave_queue = PlayerQueueQueueWaveQueue(live_playable_index=1)

        assert queue.to_dict() == {'waveQueue': {'livePlayableIndex': 1}}


class TestCommandsKeepUnknownFields:
    def test_pause_and_change_track(self) -> None:
        frame: Dict[str, JSONType] = {
            'player_state': {
                'player_queue': UNKNOWN_QUEUE,
                'status': {'paused': False, 'fake_status': 1},
                'fake_state': 2,
            },
            'devices': [{'info': {'device_id': PLAYER_DEVICE_ID}}],
            'active_device_id_optional': PLAYER_DEVICE_ID,
        }
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)
        _ = client._parse_state_frame(json.dumps(frame))

        paused = client._build_set_paused_request(paused=True).update_playing_status.playing_status.to_dict()
        changed = client._build_change_track_request(delta=1).update_player_state.player_state.to_dict()

        assert paused['fake_status'] == 1
        assert changed['fake_state'] == 2
        assert 'playerQueueInjectOptional' not in changed

    def test_unknown_enum_survives_deepcopy(self) -> None:
        original = PlayerQueue().from_dict(UNKNOWN_QUEUE)

        entity_context = deepcopy(original).entity_context

        assert isinstance(entity_context, UnknownEnumValue)
        assert entity_context.raw_value == 'FAKE_CONTEXT'
