import json
from copy import deepcopy
from dataclasses import fields
from enum import Enum
from typing import Dict, List, Optional, Tuple, Type

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music import JSONType
from yandex_music.exceptions import YnisonError
from yandex_music.ynison.models import v2
from yandex_music.ynison.models.v2._codec import (
    BOOL,
    DOUBLE,
    INT64,
    STRING,
    UINT32,
    EnumCodec,
    RepeatedCodec,
    ValueCodec,
    Wire,
    get_wire,
)
from yandex_music.ynison.models.v2.message import MessageCodec

EXPORTED: List[object] = [getattr(v2, name) for name in v2.__all__]
MESSAGES: List[Type[v2.YnisonV2Message]] = [
    item
    for item in EXPORTED
    if isinstance(item, type) and issubclass(item, v2.YnisonV2Message) and item is not v2.YnisonV2Message
]
ENUMS: List[Type[Enum]] = [item for item in EXPORTED if isinstance(item, type) and issubclass(item, Enum)]

SCALAR_SAMPLES: Dict[ValueCodec, JSONType] = {
    STRING: 'строка',
    BOOL: True,
    DOUBLE: 0.25,
    UINT32: 7,
    INT64: '-9007199254740993',
}


def get_wires(message_class: Type[v2.YnisonV2Message]) -> Dict[str, Wire]:
    described = [(item.name.rstrip('_'), get_wire(item.metadata)) for item in fields(message_class)]
    return {name: description for name, description in described if description is not None}


def make_value(codec: ValueCodec) -> JSONType:
    if isinstance(codec, RepeatedCodec):
        return [make_value(codec._item_codec), make_value(codec._item_codec)]
    if isinstance(codec, MessageCodec):
        return make_data(codec._message_class)
    if isinstance(codec, EnumCodec):
        return list(codec._enum_class.__members__)[-1]

    return SCALAR_SAMPLES[codec]


def make_data(message_class: Type[v2.YnisonV2Message], branch: Optional[str] = None) -> Dict[str, JSONType]:
    data: Dict[str, JSONType] = {}
    filled_oneofs: List[str] = []

    for name, description in get_wires(message_class).items():
        if description.oneof is not None:
            if name != branch and (branch is not None or description.oneof in filled_oneofs):
                continue
            filled_oneofs.append(description.oneof)

        data[name] = make_value(description.codec)

    return data


def to_camel_case(name: str) -> str:
    first, *rest = name.split('_')
    return first + ''.join(word.title() for word in rest)


def with_camel_case_keys(value: JSONType) -> JSONType:
    if isinstance(value, dict):
        return {to_camel_case(key): with_camel_case_keys(item) for key, item in value.items()}
    if isinstance(value, list):
        return [with_camel_case_keys(item) for item in value]

    return value


BRANCHES: List[Tuple[Type[v2.YnisonV2Message], str, str]] = [
    (message_class, description.oneof, name)
    for message_class in MESSAGES
    for name, description in get_wires(message_class).items()
    if description.oneof is not None
]


class TestSchema:
    def test_size(self) -> None:
        assert len(MESSAGES) == 71
        assert len(ENUMS) == 9
        assert sum(len(get_wires(message_class)) for message_class in MESSAGES) == 187

    @pytest.mark.parametrize('message_class', MESSAGES)
    def test_round_trip_filled(self, message_class: Type[v2.YnisonV2Message]) -> None:
        data = make_data(message_class)
        message = message_class.from_dict(data)

        assert message.to_dict() == data
        assert message_class.from_dict(json.loads(json.dumps(message.to_dict()))) == message

    @pytest.mark.parametrize('message_class', MESSAGES)
    def test_round_trip_default(self, message_class: Type[v2.YnisonV2Message]) -> None:
        message = message_class()

        assert message_class.from_dict({}) == message
        assert message_class.from_dict(message.to_dict()) == message

    @pytest.mark.parametrize('message_class', MESSAGES)
    def test_camel_case_input(self, message_class: Type[v2.YnisonV2Message]) -> None:
        data = make_data(message_class)

        assert message_class.from_dict(with_camel_case_keys(data)).to_dict() == data

    @pytest.mark.parametrize('message_class', MESSAGES)
    def test_null_is_absent(self, message_class: Type[v2.YnisonV2Message]) -> None:
        nulls: Dict[str, JSONType] = dict.fromkeys(get_wires(message_class))

        assert message_class.from_dict(nulls) == message_class()

    @pytest.mark.parametrize('message_class', MESSAGES)
    def test_unknown_field(self, message_class: Type[v2.YnisonV2Message]) -> None:
        data = make_data(message_class)
        data['fake_field'] = {'fakeKey': [1, None]}

        assert message_class.from_dict(data).to_dict() == data

    @pytest.mark.parametrize(('message_class', 'oneof', 'branch'), BRANCHES)
    def test_oneof_branch(self, message_class: Type[v2.YnisonV2Message], oneof: str, branch: str) -> None:
        message = message_class.from_dict({branch: {}})

        chosen: object = getattr(message, oneof)
        assert chosen is not None
        assert chosen is getattr(message, branch)

        sent = [name for name, description in get_wires(message_class).items() if description.oneof == oneof]
        assert [name for name in sent if name in message.to_dict()] == [branch]


class TestPresence:
    def test_optional_differs_from_default(self) -> None:
        absent = v2.ActiveDeviceCommand()
        empty = v2.ActiveDeviceCommand(device_id='')

        assert absent.to_dict() == {}
        assert empty.to_dict() == {'device_id': ''}
        assert v2.ActiveDeviceCommand.from_dict({'device_id': ''}) == empty
        assert absent != empty

    def test_optional_zero(self) -> None:
        command = v2.AddTracksToQueueCommand.from_dict({'insert_index': 0})

        assert command.insert_index == 0
        assert command.to_dict() == {'tracks': [], 'insert_index': 0}
        assert v2.AddTracksToQueueCommand().insert_index is None

    def test_required_defaults_are_sent(self) -> None:
        assert v2.PlayingStatus().to_dict() == {
            'progress_ms': '0',
            'duration_ms': '0',
            'paused': False,
            'playback_speed': 0.0,
        }
        assert v2.PlayerOptions().to_dict() == {'repeat_mode': 'REPEAT_MODE_NONE_BY_DEFAULT'}

    def test_empty_message(self) -> None:
        queue = v2.PlayerQueue.from_dict({'empty_queue': {}})

        assert queue.type == v2.EmptyQueue()
        assert queue.to_dict() == {'empty_queue': {}}
        assert v2.PlayerQueue().type is None
        assert v2.PlayerQueue().to_dict() == {}

    def test_empty_command(self) -> None:
        command = v2.PlayerCommand(pause=v2.PauseCommand(), expected_revision='fake-revision')

        assert isinstance(command.command, v2.PauseCommand)
        assert command.to_dict() == {'pause': {}, 'expected_revision': 'fake-revision'}

    def test_reserved_word(self) -> None:
        context = v2.AnalyticsContext.from_dict({'from': 'fake-from'})

        assert context.from_ == 'fake-from'
        assert context.to_dict() == {'from': 'fake-from'}

    def test_several_branches(self) -> None:
        command = v2.PlayerCommand(play=v2.PlayCommand(), pause=v2.PauseCommand())

        with pytest.raises(v2.YnisonMessageError, match='oneof command'):
            _ = command.to_dict()
        with pytest.raises(v2.YnisonMessageError, match=r'^forwarded_player_command: .*oneof command'):
            _ = v2.PutYnisonStateResponse.from_dict({'forwarded_player_command': {'play': {}, 'pause': {}}})


class TestUnknownValues:
    @pytest.mark.parametrize('value', ['FAKE_MODE', 'UNRECOGNIZED', 100500, -1])
    def test_enum(self, value: JSONType) -> None:
        options = v2.PlayerOptions.from_dict({'repeatMode': value})

        assert options.repeat_mode is v2.RepeatMode.UNRECOGNIZED
        assert options.to_dict() == {'repeat_mode': value}

    def test_enum_by_number(self) -> None:
        assert v2.PlayerOptions.from_dict({'repeat_mode': 2}).repeat_mode is v2.RepeatMode.REPEAT_MODE_ALL

    def test_changed_enum_replaces_unknown_value(self) -> None:
        options = v2.PlayerOptions.from_dict({'repeat_mode': 'FAKE_MODE'})
        options.repeat_mode = v2.RepeatMode.REPEAT_MODE_ONE

        assert options.to_dict() == {'repeat_mode': 'REPEAT_MODE_ONE'}

    def test_unrecognized_without_source(self) -> None:
        options = v2.PlayerOptions(repeat_mode=v2.RepeatMode.UNRECOGNIZED)

        with pytest.raises(v2.YnisonMessageError, match=r'^repeat_mode: UNRECOGNIZED'):
            _ = options.to_dict()

    def test_unknown_branch(self) -> None:
        data: Dict[str, JSONType] = {'fake_command': {}, 'expected_revision': 'fake-revision'}
        command = v2.PlayerCommand.from_dict(data)

        assert command.command is None
        assert command.to_dict() == data

    def test_affects_equality(self) -> None:
        first = v2.PlayerOptions.from_dict({'repeat_mode': 'FAKE_MODE'})
        second = v2.PlayerOptions.from_dict({'repeat_mode': 'OTHER_FAKE_MODE'})

        assert first != second
        assert first == deepcopy(first)

    def test_evolve(self) -> None:
        source = v2.DeviceInfo.from_dict({'type': 'FAKE_FRIDGE', 'fake_field': 1, 'title': 'Старое'})
        result = source.evolve(title='Новое')

        assert result.to_dict() == {**source.to_dict(), 'title': 'Новое'}
        assert source.title == 'Старое'

        result.type = v2.DeviceType.WEB
        assert source.to_dict()['type'] == 'FAKE_FRIDGE'

    def test_evolve_unknown_name(self) -> None:
        with pytest.raises(TypeError, match='fake_name'):
            _ = v2.DeviceInfo().evolve(fake_name=1)


class TestNumbers:
    @pytest.mark.parametrize('value', [9223372036854775807, '9223372036854775807'])
    def test_int64(self, value: JSONType) -> None:
        command = v2.SeekCommand.from_dict({'position_ms': value})

        assert command.position_ms == 9223372036854775807
        assert command.to_dict() == {'position_ms': '9223372036854775807'}

    def test_whole_float(self) -> None:
        assert v2.PlayItemCommand.from_dict({'index': 3.0}).to_dict() == {'index': 3}

    @pytest.mark.parametrize('value', [1, 1.0, '1.0'])
    def test_double(self, value: JSONType) -> None:
        assert v2.SetPlaybackSpeedCommand.from_dict({'speed': value}).speed == pytest.approx(1.0)


class TestInvalidData:
    @pytest.mark.parametrize(
        ('message_class', 'data', 'path'),
        [
            (v2.PlayItemCommand, {'index': -1}, 'index'),
            (v2.PlayItemCommand, {'index': 2**32}, 'index'),
            (v2.PlayItemCommand, {'index': 1.5}, 'index'),
            (v2.PlayItemCommand, {'index': True}, 'index'),
            (v2.PlayItemCommand, {'index': 'fake'}, 'index'),
            (v2.SeekCommand, {'position_ms': str(2**63)}, 'position_ms'),
            (v2.SeekCommand, {'position_ms': []}, 'position_ms'),
            (v2.DeviceVolume, {'volume': 'fake'}, 'volume'),
            (v2.DeviceVolume, {'volume': 'NaN'}, 'volume'),
            (v2.DeviceVolume, {'volume': 10**400}, 'volume'),
            (v2.DeviceVolume, {'volume': False}, 'volume'),
            (v2.PlayingStatus, {'paused': 0}, 'paused'),
            (v2.Track, {'id': 1}, 'id'),
            (v2.PlayerOptions, {'repeat_mode': {}}, 'repeat_mode'),
            (v2.PlayerOptions, {'shuffle': []}, 'shuffle'),
            (v2.PlayerOptions, {'shuffle': {'playable_indices': {}}}, 'shuffle.playable_indices'),
            (v2.PlayerOptions, {'shuffle': {'playableIndices': [0, None]}}, r'shuffle.playable_indices\[1\]'),
            (
                v2.PlayerQueue,
                {'wave_queue': {'playable_list': [{}, {'track': {'id': []}}]}},
                r'wave_queue.playable_list\[1\].track.id',
            ),
        ],
    )
    def test_decode(self, message_class: Type[v2.YnisonV2Message], data: Dict[str, JSONType], path: str) -> None:
        with pytest.raises(v2.YnisonMessageError, match=f'^{path}: '):
            _ = message_class.from_dict(data)

    @pytest.mark.parametrize('data', [None, [], 'fake', 1])
    def test_not_an_object(self, data: JSONType) -> None:
        with pytest.raises(v2.YnisonMessageError, match=r'^ожидается объект'):
            _ = v2.PlayerState.from_dict(data)

    def test_error_class_and_text(self) -> None:
        with pytest.raises(YnisonError) as error_info:
            _ = v2.PlayItemCommand.from_dict({'index': 'fake-secret'})

        assert isinstance(error_info.value, ValueError)
        assert 'fake-secret' not in str(error_info.value)

    @pytest.mark.parametrize(
        ('name', 'value'),
        [('state', v2.EmptyQueue()), ('version', {'revision': 'fake-revision'})],
    )
    def test_encode_message(self, name: str, value: object) -> None:
        snapshot = v2.PlayerStateSnapshot().evolve(**{name: value})

        with pytest.raises(v2.YnisonMessageError, match=f'^{name}: '):
            _ = snapshot.to_dict()

    @pytest.mark.parametrize(
        ('message', 'path'),
        [
            (v2.PlayItemCommand(index=-1), 'index'),
            (v2.DeviceVolume(volume=float('inf')), 'volume'),
            (v2.PlayItemCommand().evolve(index=None), 'index'),
            (v2.Shuffle().evolve(playable_indices='01'), 'playable_indices'),
            (v2.Shuffle(playable_indices=[0, -1]), r'playable_indices\[1\]'),
            (v2.PlayerOptions().evolve(repeat_mode=v2.ShuffleMode.SHUFFLE_MODE_ON), 'repeat_mode'),
        ],
    )
    def test_encode_scalar(self, message: v2.YnisonV2Message, path: str) -> None:
        with pytest.raises(v2.YnisonMessageError, match=f'^{path}: '):
            _ = message.to_dict()


def test_connect_command() -> None:
    request = v2.PutYnisonStateRequest(
        connect_command=v2.ConnectCommand(
            device_snapshot=v2.DeviceSnapshot(
                info=v2.DeviceInfo(
                    device_id='fake-device',
                    title='Плеер',
                    type=v2.DeviceType.WEB,
                    app_name='fake-app',
                    app_version='1.0',
                ),
                capabilities=v2.DeviceCapabilities(can_be_player=True, can_be_volume_controlled=True),
                volume_info=v2.DeviceVolume(),
                connection_type=v2.ConnectionType.SPECTATOR,
            ),
            player_state_snapshot=v2.PlayerStateSnapshot(
                state=v2.PlayerState(
                    playing_status=v2.PlayingStatus(paused=True, playback_speed=1),
                    queue=v2.PlayerQueue(
                        empty_queue=v2.EmptyQueue(),
                        analytics_context=v2.AnalyticsContext(from_='fake-from'),
                    ),
                    options=v2.PlayerOptions(),
                    fallback_meta=v2.FallbackPlayableMeta(),
                ),
                version=v2.PlayerStateVersion(revision='fake-revision'),
            ),
        ),
        rid='fake-request',
        target_api_version=v2.ApiVersion(version='0.0.1'),
    )

    assert request.to_dict() == {
        'connect_command': {
            'device_snapshot': {
                'info': {
                    'device_id': 'fake-device',
                    'title': 'Плеер',
                    'type': 'WEB',
                    'app_name': 'fake-app',
                    'app_version': '1.0',
                },
                'capabilities': {
                    'can_be_player': True,
                    'can_be_remote_controller': False,
                    'can_be_volume_controlled': True,
                },
                'volume_info': {'volume': 0},
                'connection_type': 'SPECTATOR',
                'is_currently_active': False,
            },
            'player_state_snapshot': {
                'state': {
                    'playing_status': {'duration_ms': '0', 'progress_ms': '0', 'paused': True, 'playback_speed': 1},
                    'queue': {'empty_queue': {}, 'analytics_context': {'from': 'fake-from'}},
                    'options': {'repeat_mode': 'REPEAT_MODE_NONE_BY_DEFAULT'},
                    'fallback_meta': {'title': ''},
                },
                'version': {'action_timestamp_ms': '0', 'revision': 'fake-revision'},
            },
        },
        'rid': 'fake-request',
        'activity_interception_type': 'DO_NOT_INTERCEPT_BY_DEFAULT',
        'target_api_version': {'version': '0.0.1'},
    }
