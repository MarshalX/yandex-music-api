from copy import copy, deepcopy
from typing import Dict

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

import betterproto

from yandex_music.exceptions import YnisonError
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison.models.ynison_state import (
    Playable,
    PlayablePlayableType,
    PlayerQueue,
    PlayerQueueQueue,
    PlayingStatus,
    PutYnisonStateResponse,
)

FRAME: Dict[str, object] = {
    'player_state': {
        'status': {'progress_ms': '1500', 'duration_ms': 200000, 'paused': True, 'playback_speed': 1.5},
        'playerQueue': {
            'current_playable_index': 1,
            'entityType': 'ALBUM',
            'playable_list': [
                {'playable_id': '1', 'playable_type': 'TRACK', 'from': 'fake-from', 'album_id_optional': '10'},
                {'playableId': '2', 'playableType': 2, 'trackInfo': {'trackSourceKey': 7}},
            ],
            'shuffle_optional': {'playable_indices': [1, 0]},
            'queue': {'wave_queue': {'live_playable_index': 3}},
        },
    },
    'devices': [{'info': {'device_id': 'fake', 'type': 'WEB'}, 'volume_info': {'volume': 0.25}}],
    'timestamp_ms': '1000',
    'rid': None,
}


class TestParsing:
    def test_all_field_kinds(self) -> None:
        state = PutYnisonStateResponse().from_dict(FRAME)
        queue = state.player_state.player_queue

        assert (state.timestamp_ms, state.rid) == (1000, '')
        assert (state.player_state.status.progress_ms, state.player_state.status.playback_speed) == (1500, 1.5)
        assert [item.playable_id for item in queue.playable_list] == ['1', '2']
        assert [item.playable_type for item in queue.playable_list] == [
            PlayablePlayableType.TRACK,
            PlayablePlayableType.LOCAL_TRACK,
        ]
        assert (queue.playable_list[0].from_, queue.playable_list[0].album_id_optional) == ('fake-from', '10')
        assert queue.playable_list[1].track_info.track_source_key == 7
        assert queue.shuffle_optional.playable_indices == [1, 0]
        assert queue.queue.wave_queue.live_playable_index == 3
        assert state.devices[0].volume_info.volume == 0.25

    def test_binary_form_is_the_same_as_of_constructed_message(self) -> None:
        parsed = Playable().from_dict({'playableId': '1', 'playableType': 'TRACK', 'title': 'Fake'})
        constructed = Playable(playable_id='1', playable_type=PlayablePlayableType.TRACK, title='Fake')

        assert parsed == constructed
        assert bytes(parsed) == bytes(constructed)

    def test_items_do_not_share_nested_messages(self) -> None:
        first, second = PlayerQueue().from_dict({'playable_list': [{}, {}]}).playable_list
        first.track_info.track_source_key = 5

        assert second.track_info.track_source_key == 0
        assert Playable().track_info.track_source_key == 0

    def test_presence_of_nested_message(self) -> None:
        state = PutYnisonStateResponse().from_dict({'player_state': {}})

        assert betterproto.serialized_on_wire(state.player_state)
        assert not betterproto.serialized_on_wire(state.player_state.status)

    def test_selected_oneof(self) -> None:
        queue = PlayerQueueQueue().from_dict({'wave_queue': {'live_playable_index': 1}})

        assert betterproto.which_one_of(queue, 'type')[0] == 'wave_queue'
        assert queue.generative_queue.id == ''

    @pytest.mark.parametrize(
        'data',
        [
            {'player_state': []},
            {'player_state': {'player_queue': {'playable_list': {}}}},
            {'devices': [None]},
            {'timestamp_ms': 'fake'},
            {'timestamp_ms': []},
            {'timestamp_ms': float('inf')},
        ],
    )
    def test_malformed_value(self, data: Dict[str, object]) -> None:
        with pytest.raises(YnisonError):
            _ = V1Adapter().decode(data, 1)


class TestCopies:
    def test_copies_are_independent(self) -> None:
        original = PlayerQueue().from_dict({'playable_list': [{'playable_id': '1'}], 'fake': {'key': [1]}})
        deep = deepcopy(original)
        shallow = copy(original)
        deep.playable_list[0].playable_id = '2'
        shallow.current_playable_index = 5

        assert original.playable_list[0].playable_id == '1'
        assert original.current_playable_index == 0
        assert deep.to_dict()['fake'] == {'key': [1]}
        assert shallow.to_dict()['fake'] == {'key': [1]}

    def test_copy_of_empty_message(self) -> None:
        assert deepcopy(PlayingStatus()) == PlayingStatus()
