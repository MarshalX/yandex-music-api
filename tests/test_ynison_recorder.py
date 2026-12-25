import builtins
import dataclasses
import json
import random
import re
import stat
import sys
from enum import Enum
from pathlib import Path
from typing import Dict, Iterator, List, Tuple, Type, Union, get_args, get_origin

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

import betterproto

from yandex_music import JSONType
from yandex_music.ynison import FrameRecorder, YnisonClient
from yandex_music.ynison._core.versions import is_linked_version, link_version
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison._protocol.v2 import V2Adapter
from yandex_music.ynison.models import v2, ynison_redirect, ynison_state
from yandex_music.ynison.models.message import YnisonMessage
from yandex_music.ynison.models.v2._codec import get_wire
from yandex_music.ynison.models.ynison_state import PutYnisonStateResponse
from yandex_music.ynison.playback import StateVersion

from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    FakeYnisonServer,
    SharedState,
    make_playing_status,
    make_queue,
    make_state,
    wait_until,
)
from .ynison_fake_server_v2 import make_v2_state

MessageClass = Union[Type[betterproto.Message], Type[v2.YnisonV2Message]]

SECRETS = (
    'secret-device',
    'Secret Kitchen',
    'secret-track',
    'https://secret.example',
    'secret-new-field',
    '987654321',
    '555666777',
)
FRAME = json.dumps(
    {
        'player_state': {
            'player_queue': {
                'playable_list': [
                    {'playable_id': 'secret-track', 'playable_type': 'TRACK', 'title': 'Secret Kitchen'},
                    {'playable_id': '987654321', 'cover_url_optional': 'https://secret.example'},
                    {'playable_id': '987654321'},
                ],
                'entity_type': 'PLAYLIST',
                'current_playable_index': 1,
            },
            'status': {
                'progress_ms': '1000',
                'duration_ms': '200000',
                'paused': True,
                'version': {'device_id': 'secret-device', 'version': '987654321', 'timestamp_ms': '1600000000000'},
            },
        },
        'devices': [{'info': {'device_id': 'secret-device'}, 'volume': 0.37}],
        'future_field': {'nested': ['secret-new-field'], 'account': 555666777, 'count': 3},
    }
)


class BaitFactory:
    """Создаёт значения, по которым видно, что они попали в файл без замены."""

    def __init__(self, seed: int) -> None:
        self.random = random.Random(seed)  # noqa: S311
        self.baits: List[str] = []

    def make_text(self) -> str:
        return self._remember(f'{self.random.choice(("bait", "BAIT_", "https://bait/"))}{self._make_digits()}')

    def make_number(self) -> int:
        return int(self._remember(self._make_digits()))

    def make_fraction(self) -> float:
        value = self.random.uniform(5, 1000)
        _ = self._remember(str(value))
        return value

    def make_scalar(self) -> JSONType:
        kind = self.random.randrange(5)
        if kind == 0:
            return self.make_number()
        if kind == 1:
            return self.make_fraction()

        return self.make_text() if kind < 4 else self._remember(self._make_digits())

    def make_value(self, names: List[str], depth: int) -> JSONType:
        kind = self.random.randrange(4) if depth > 0 else 0
        if kind == 1:
            return [self.make_value(names, depth - 1) for _ in range(3)]
        if kind > 1:
            return self.make_object(names, depth - 1)

        return self.make_scalar()

    def make_object(self, names: List[str], depth: int) -> Dict[str, JSONType]:
        result = {name: self.make_value(names, depth) for name in self.random.sample(names, 5)}
        result[self.make_text()] = self.make_value(names, depth)
        result[self._remember(self._make_digits())] = self.make_scalar()

        return result

    def _make_digits(self) -> str:
        return str(self.random.randrange(7 * 10**17, 8 * 10**17))

    def _remember(self, bait: str) -> str:
        self.baits.append(bait)
        return bait

    def find_leaks(self, text: str) -> List[str]:
        return [bait for bait in self.baits if bait in text]


def iter_field_names() -> Iterator[str]:
    for module in (ynison_state, ynison_redirect, v2):
        for item in vars(module).values():
            if isinstance(item, type) and dataclasses.is_dataclass(item):
                yield from (field.name for field in dataclasses.fields(item) if not field.name.startswith('_'))


def get_names() -> List[str]:
    names = {name.rstrip('_') for name in iter_field_names()}
    camel_names = {re.sub(r'_([a-z])', lambda match: match.group(1).upper(), name) for name in names}
    details = {
        'command_applied',
        'contract_code',
        'details',
        'error',
        'extra_headers',
        'grpc_code',
        'http_code',
        'http_status',
        'message',
        'reason',
        'ynison-backoff-millis',
        'ynison-error-code',
        'ynison-go-away-for-seconds',
    }

    return sorted(names | camel_names | details)


def fill_with_baits(value: JSONType, factory: BaitFactory) -> JSONType:
    if isinstance(value, dict):
        filled = {name: fill_with_baits(item, factory) for name, item in value.items()}
        return {**filled, factory.make_text(): factory.make_scalar()}
    if isinstance(value, list):
        return [fill_with_baits(item, factory) for item in value]
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, str) and not value.isdigit():
        return factory.make_text()

    return str(factory.make_number()) if isinstance(value, str) else factory.make_number()


def get_message_classes() -> List[MessageClass]:
    items = [item for module in (ynison_state, ynison_redirect, v2) for item in vars(module).values()]
    classes = [
        item for item in items if isinstance(item, type) and issubclass(item, (betterproto.Message, v2.YnisonV2Message))
    ]

    return [item for item in classes if item not in {betterproto.Message, YnisonMessage, v2.YnisonV2Message}]


def get_schema_id(schema_class: MessageClass) -> str:
    return f'{schema_class.__module__.split(".")[3]}-{schema_class.__name__}'


def parse(schema_class: MessageClass, data: JSONType) -> None:
    source = get_object(data)
    if issubclass(schema_class, v2.YnisonV2Message):
        _ = schema_class.from_dict(source)
    else:
        _ = bytes(schema_class().from_dict(dict(source)))


def get_shape(value: JSONType) -> JSONType:
    if isinstance(value, dict):
        return {name: get_shape(item) for name, item in value.items()}

    return [get_shape(item) for item in value] if isinstance(value, list) else type(value).__name__


class FrameFactory:
    """Заполняет все поля сообщения значениями подходящих типов."""

    def __init__(self, seed: int) -> None:
        self._random = random.Random(seed)  # noqa: S311

    def make_message(self, schema_class: MessageClass, depth: int = 4) -> Dict[str, JSONType]:
        groups: Dict[str, List[str]] = {}
        annotations: Dict[str, object] = {}
        assert dataclasses.is_dataclass(schema_class)

        for item in dataclasses.fields(schema_class):
            if not item.name.startswith('_'):
                annotations[item.name] = item.type
                groups.setdefault(self._get_group(item), []).append(item.name)

        names = [self._random.choice(group) for group in groups.values()]
        values = {name: self._make_value(schema_class, name, annotations[name], depth) for name in names}

        return {name.rstrip('_'): value for name, value in values.items() if value is not None}

    @staticmethod
    def _get_group(item: 'dataclasses.Field[object]') -> str:
        wire = get_wire(item.metadata)
        group = wire.oneof if wire is not None else betterproto.FieldMetadata.get(item).group

        return group if group is not None else item.name

    def _make_value(self, owner: MessageClass, name: str, annotation: object, depth: int) -> JSONType:
        arguments = [item for item in get_args(annotation) if item is not type(None)]
        if len(arguments) > 0:
            value = self._make_value(owner, name, arguments[0], depth)
            return [value, value] if get_origin(annotation) is list and value is not None else value

        kind = self._resolve(owner, annotation)
        if issubclass(kind, (betterproto.Message, v2.YnisonV2Message)):
            return self.make_message(kind, depth - 1) if depth > 0 else None
        if issubclass(kind, (Enum, betterproto.Enum)):
            return self._random.choice([item for item in kind.__members__ if item != 'UNRECOGNIZED'])

        return self._make_scalar(name, kind)

    @staticmethod
    def _resolve(owner: MessageClass, annotation: object) -> type:
        name = annotation if isinstance(annotation, str) else getattr(annotation, '__forward_arg__', None)
        kind: object = annotation if name is None else getattr(sys.modules[owner.__module__], name, None)
        kind = getattr(builtins, str(name)) if kind is None else kind
        assert isinstance(kind, type)

        return kind

    def _make_scalar(self, name: str, kind: type) -> JSONType:
        if kind is bool:
            return self._random.random() < 0.5
        if kind is float:
            return self._random.choice([0.37, '0.37'])
        if kind is str:
            return self._random.choice(['bait', '987654321', 'bait-1'])

        assert kind is int
        if not name.endswith('_ms') and name not in {'id', 'session_id', 'version'}:
            return self._random.randrange(1, 100)

        number = self._random.randrange(10**17, 10**18)

        return self._random.choice([number, str(number)])


def get_object(value: JSONType, *path: str) -> Dict[str, JSONType]:
    for name in path:
        assert isinstance(value, dict)
        value = value[name]
    assert isinstance(value, dict)

    return value


@pytest.fixture
def recorder(tmp_path: Path) -> FrameRecorder:
    return FrameRecorder(tmp_path / 'frames.jsonl')


class TestFrameRecorder:
    def test_no_secrets(self, recorder: FrameRecorder) -> None:
        text = json.dumps(recorder.anonymize(FRAME), ensure_ascii=False)

        assert [secret for secret in SECRETS if secret in text] == []
        assert '0.37' not in text
        assert '1600000000000' not in text

    def test_structure_is_kept(self, recorder: FrameRecorder) -> None:
        frame = recorder.anonymize(FRAME)
        response = PutYnisonStateResponse().from_json(json.dumps(frame))
        queue = response.player_state.player_queue

        assert queue.playable_list[1].playable_id == queue.playable_list[2].playable_id
        assert queue.playable_list[0].playable_id != queue.playable_list[1].playable_id
        assert queue.current_playable_index == 1
        assert queue.entity_type.name == 'PLAYLIST'
        assert response.devices[0].info.device_id == response.player_state.status.version.device_id
        assert isinstance(frame, dict)
        assert 'future_field' not in frame
        assert 0 < response.player_state.status.progress_ms < response.player_state.status.duration_ms

    def test_broken_frame(self, recorder: FrameRecorder) -> None:
        assert recorder.anonymize('secret-device') is None

    def test_client_records_both_directions(self, tmp_path: Path) -> None:
        path = tmp_path / 'frames.jsonl'
        client = YnisonClient('secret-token', device_id=CLIENT_DEVICE_ID)
        client.record_frames(FrameRecorder(path))
        _ = client._dump_request(client._full_state_request())
        _ = client._parse_state_frame(make_state().to_json())
        client.record_frames(None)
        _ = client._parse_state_frame(make_state().to_json())

        lines = path.read_text(encoding='UTF-8').splitlines()

        assert [json.loads(line)['direction'] for line in lines] == ['request', 'response']
        assert CLIENT_DEVICE_ID not in lines[0]
        assert 'secret-token' not in ''.join(lines)

    def test_aliases_differ_between_runs(self, tmp_path: Path) -> None:
        path = tmp_path / 'frames.jsonl'
        first, second = FrameRecorder(path), FrameRecorder(path)
        first.record_request(json.dumps({'device_id': 'fake-first', 'session_id': 111}))
        second.record_request(json.dumps({'device_id': 'fake-second', 'session_id': 222}))

        frames = [get_object(json.loads(line), 'frame') for line in path.read_text(encoding='UTF-8').splitlines()]

        assert frames[0]['device_id'] != frames[1]['device_id']
        assert frames[0]['session_id'] != frames[1]['session_id']


class TestBaits:
    @pytest.mark.parametrize('name', get_names())
    def test_every_field(self, recorder: FrameRecorder, name: str) -> None:
        factory = BaitFactory(0)
        values: List[JSONType] = [factory.make_text(), factory.make_number(), str(factory.make_number())]
        values.extend([factory.make_fraction(), -factory.make_number(), [factory.make_text(), factory.make_number()]])
        values.append({factory.make_text(): factory.make_text()})

        for value in values:
            assert factory.find_leaks(json.dumps(recorder.anonymize(json.dumps({name: value})))) == []

    @pytest.mark.parametrize('seed', range(30))
    def test_random_frames(self, tmp_path: Path, seed: int) -> None:
        factory = BaitFactory(seed)
        names = get_names()
        path = tmp_path / 'frames.jsonl'
        recorder = FrameRecorder(path)

        for _ in range(10):
            recorder.record_request(json.dumps(factory.make_object(names, 2)))
            recorder.record_response(json.dumps(factory.make_object(names, 2)))

        assert len(factory.baits) > 100
        assert factory.find_leaks(path.read_text(encoding='UTF-8')) == []

    @pytest.mark.parametrize('version', ['v1', 'v2'])
    def test_valid_frames(self, tmp_path: Path, version: str) -> None:
        response = v2.PutYnisonStateResponse(full_state=make_v2_state(), rid='fake')
        source: JSONType = json.loads(make_state().to_json() if version == 'v1' else json.dumps(response.to_dict()))
        factory = BaitFactory(1)
        path = tmp_path / 'frames.jsonl'
        FrameRecorder(path).record_response(json.dumps(fill_with_baits(source, factory)))

        assert factory.find_leaks(path.read_text(encoding='UTF-8')) == []

    def test_unknown_enum_value(self, recorder: FrameRecorder) -> None:
        frame = get_object(recorder.anonymize(json.dumps({'entity_type': 'BAIT', 'type': 'WEB', 'title': 'WEB'})))

        assert frame['type'] == 'WEB'
        assert 'BAIT' not in str(frame['entity_type'])
        assert frame['title'] != 'WEB'


class TestKeptTypes:
    @pytest.mark.parametrize('seed', range(3))
    @pytest.mark.parametrize('schema_class', get_message_classes(), ids=get_schema_id)
    def test_frame_is_parsed(self, recorder: FrameRecorder, schema_class: MessageClass, seed: int) -> None:
        source = FrameFactory(seed).make_message(schema_class)
        _ = parse(schema_class, source)
        frame = recorder.anonymize(json.dumps(source))

        _ = parse(schema_class, frame)
        assert get_shape(frame) == get_shape(source)

    @pytest.mark.parametrize('value', ['987654321', 987654321, '-987654321'])
    def test_numeric_id(self, recorder: FrameRecorder, value: JSONType) -> None:
        devices: List[JSONType] = [{'session': {'id': item}} for item in (value, value, '123456789')]
        frame = recorder.anonymize(json.dumps({'devices': devices}))
        sessions = [device.session.id for device in PutYnisonStateResponse().from_json(json.dumps(frame)).devices]

        assert sessions[0] == sessions[1] != sessions[2]
        assert '987654321' not in json.dumps(frame)

    def test_same_digits_in_other_field(self, recorder: FrameRecorder) -> None:
        frame = get_object(recorder.anonymize(json.dumps({'id': '987654321', 'playable_id': '987654321'})))

        assert frame['id'] == frame['playable_id']


class TestLinkedVersions:
    BASES = ('1000000005001', '5000000000000', '123456789012345678', '1234567890123456789')

    @staticmethod
    def make_version(number: str, base: str) -> str:
        return link_version(StateVersion(id=number), base).id

    @staticmethod
    def get_links(versions: List[str]) -> List[bool]:
        return [is_linked_version(StateVersion(id=version), base) for version in versions for base in versions]

    @pytest.mark.parametrize('is_number', [False, True])
    @pytest.mark.parametrize('is_reversed', [False, True])
    def test_links_are_kept(self, recorder: FrameRecorder, is_number: bool, is_reversed: bool) -> None:
        linked = [self.make_version(f'98765432109876543{index}', base) for index, base in enumerate(self.BASES)]
        chained = [self.make_version(f'87654321098765432{index}', base) for index, base in enumerate(linked)]
        versions = [*self.BASES, *linked, *chained, '7', '8000000001', '555555555555555555', 'bait-revision', '0']
        if is_reversed:
            versions.reverse()

        values = [int(version) if is_number and version.isdecimal() else version for version in versions]
        frames = [get_object(recorder.anonymize(json.dumps({'version': value}))) for value in values]
        written = [str(frame['version']) for frame in frames]

        assert self.get_links(written) == self.get_links(versions)
        assert sum(self.get_links(versions)) >= 7
        assert len(set(written)) == len(set(versions))
        assert all(isinstance(frame['version'], type(value)) for frame, value in zip(frames, values))
        assert all(int(version) < 2**63 for version in written if version.isdecimal())

    def test_halves_are_hidden(self, recorder: FrameRecorder) -> None:
        text = json.dumps(recorder.anonymize(json.dumps({'version': '123456789987654321', 'id': '123456789'})))

        assert '123456789' not in text
        assert '987654321' not in text

    @pytest.mark.parametrize('small', [7, 70, 999])
    def test_short_id_does_not_show_its_digits(self, tmp_path: Path, small: int) -> None:
        steps: List[List[int]] = []

        for index, number in enumerate((small * 10**9 + small, 1_234_567_891)):
            recorder = FrameRecorder(tmp_path / f'{index}.jsonl')
            frame = {'id': str(number), 'version': small, 'playable_id': str(number), 'session_id': str(small)}
            written = get_object(recorder.anonymize(json.dumps(frame)))
            values = [int(str(written[name])) for name in frame]
            steps.append([value - values[0] for value in values])

        assert steps[0] == steps[1]
        assert steps[0][2] == 0
        assert steps[0][1] == steps[0][3] != 0

    def test_v1_frames(self, recorder: FrameRecorder) -> None:
        adapter = V1Adapter()
        base = '123456789012345678'
        versions: List[StateVersion] = []

        for number in (base, self.make_version('987654321098765432', base)):
            queue = make_queue(4)
            queue.version.version = int(number)
            frame = recorder.anonymize(make_state(queue=queue).to_json())
            update = adapter.decode(dict(get_object(frame)), 0)
            assert update.queue is not None
            assert update.queue.version is not None
            versions.append(update.queue.version)

        assert is_linked_version(versions[1], versions[0].id)
        assert not is_linked_version(versions[0], versions[1].id)


class TestKeptStructure:
    def test_v2(self, recorder: FrameRecorder) -> None:
        source = v2.PutYnisonStateResponse(full_state=make_v2_state(), rid='fake').to_dict()
        frame = recorder.anonymize(json.dumps(source))
        state = v2.PutYnisonStateResponse.from_dict(frame).full_state

        assert state is not None
        kept = get_object(frame, 'full_state', 'player_state', 'state')
        queue = get_object(kept, 'queue', 'wave_queue')
        status = get_object(kept, 'playing_status')
        devices = get_object(frame, 'full_state')['devices']

        assert isinstance(devices, list)
        assert state.active_device_id == get_object(devices[0], 'info')['device_id']
        assert get_object(devices[0], 'info')['type'] == 'ANDROID'
        assert isinstance(queue['playable_list'], list)
        assert len(queue['playable_list']) == queue['live_playable_index'] == 3
        assert 0 < int(str(status['progress_ms'])) < int(str(status['duration_ms']))
        assert 'Track 0' not in json.dumps(frame)

    def test_durations_are_independent(self, recorder: FrameRecorder) -> None:
        ratios = set()
        for duration in range(100_000, 110_000, 1_000):
            source = json.dumps({'progress_ms': str(duration), 'duration_ms': duration})
            frame = get_object(recorder.anonymize(source))
            assert int(str(frame['progress_ms'])) <= int(str(frame['duration_ms']))
            assert recorder.anonymize(source) == frame
            ratios.add(round(int(str(frame['duration_ms'])) / duration, 4))

        assert len(ratios) > 5

    def test_error_frame(self, recorder: FrameRecorder) -> None:
        details = {
            'ynison-error-code': '300100001',
            'ynison-backoff-millis': '0:1000:5000:30000',
            'ynison-go-away-for-seconds': '3600',
        }
        error = {'grpc_code': 14, 'http_code': 503, 'http_status': 'Service Unavailable', 'details': details}

        frame = recorder.anonymize(json.dumps({'error': {**error, 'message': 'bait'}}))

        kept = get_object(frame, 'error')
        assert str(kept.pop('message')).startswith('message-')
        assert kept == error

    @pytest.mark.parametrize('value', ['NaN', 'Infinity', '1e400', f'1{"0" * 400}'])
    @pytest.mark.parametrize('key', ['duration_ms', 'timestamp_ms', 'progress_ms', 'version', 'id', 'index'])
    def test_invalid_number(self, recorder: FrameRecorder, key: str, value: str) -> None:
        assert recorder.anonymize(f'{{"{key}": {value}}}') == {key: 0}

    @pytest.mark.parametrize(
        'name', ['session_id', 'id', 'version', 'timestamp_ms', 'duration_ms', 'volume_granularity']
    )
    @pytest.mark.parametrize('value', [7, '7'])
    def test_small_number(self, recorder: FrameRecorder, name: str, value: JSONType) -> None:
        frame = get_object(recorder.anonymize(json.dumps({name: value})))

        assert str(frame[name]) != '7'

    @pytest.mark.parametrize('value', [7, 0.25, 'BAIT', 'bait', '7'])
    def test_unknown_name_of_letters(self, recorder: FrameRecorder, value: JSONType) -> None:
        text = json.dumps(recorder.anonymize(json.dumps({'nickname': value})))
        name, result = text.strip('{}').split(': ')

        assert 'nickname' not in name
        assert result.strip('"') != str(value)

    @pytest.mark.parametrize('name', ['type', 'entity_type', 'repeat_mode', 'source_type'])
    def test_uppercase_value(self, recorder: FrameRecorder, name: str) -> None:
        assert 'JOHN_SMITH' not in json.dumps(recorder.anonymize(json.dumps({name: 'JOHN_SMITH'})))


class TestTimeline:
    @staticmethod
    def make_status(progress_ms: int, duration_ms: int, timestamp_ms: int) -> str:
        status = {'progress_ms': str(progress_ms), 'duration_ms': str(duration_ms)}

        return json.dumps({'status': status, 'timestamp_ms': str(timestamp_ms)})

    @staticmethod
    def read_status(frame: JSONType) -> Tuple[int, int, int]:
        status = get_object(frame, 'status')

        return (
            int(str(status['progress_ms'])),
            int(str(status['duration_ms'])),
            int(str(get_object(frame)['timestamp_ms'])),
        )

    @staticmethod
    def get_times(recorder: FrameRecorder, values: List[int]) -> List[int]:
        frames = [recorder.anonymize(json.dumps({'timestamp_ms': value})) for value in values]

        return [int(str(get_object(frame)['timestamp_ms'])) for frame in frames]

    def test_duration_is_not_restored(self, tmp_path: Path) -> None:
        rng = random.Random(5)  # noqa: S311
        durations = [rng.randrange(120_000, 400_000) for _ in range(20)]
        restored: List[float] = []

        for index, duration in enumerate(durations):
            recorder = FrameRecorder(tmp_path / f'{index}.jsonl')
            start = self.read_status(recorder.anonymize(self.make_status(1_000, duration, 1_600_000_000_000)))
            end = self.read_status(recorder.anonymize(self.make_status(61_000, duration, 1_600_000_060_000)))
            speed = (end[0] - start[0]) / (end[2] - start[2])
            restored.append(start[1] / speed)
            restored.append(start[1] * 60_000 / (end[0] - start[0]))

        assert [value for value in restored if any(abs(value - duration) < 1_000 for duration in durations)] == []

    def test_only_order_of_positions_is_kept(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr('yandex_music.ynison.recorder._FAKE_DURATION_MS', (100_000, 100_001))
        written: List[List[Tuple[int, int, int]]] = []
        for index, positions in enumerate(((1_000, 2_000, 90_000), (50_000, 170_000, 171_000))):
            recorder = FrameRecorder(tmp_path / f'{index}.jsonl')
            frames = [recorder.anonymize(self.make_status(value, 200_000, value)) for value in positions]
            written.append([self.read_status(frame) for frame in frames])

        assert written[0] == written[1]

    def test_order_of_positions(self, recorder: FrameRecorder) -> None:
        rng = random.Random(1)  # noqa: S311
        values = [rng.randrange(1, 200_000) for _ in range(300)]
        frames = [self.read_status(recorder.anonymize(self.make_status(value, 200_000, 1))) for value in values]
        positions = [frame[0] for frame in frames]

        assert [positions[index] for index in sorted(range(300), key=values.__getitem__)] == sorted(positions)
        assert all(0 < position < frames[0][1] for position in positions)
        assert len(set(positions)) > 250

    def test_end_of_track(self, recorder: FrameRecorder) -> None:
        for value in (200_000, 250_000):
            position, duration, _ = self.read_status(recorder.anonymize(self.make_status(value, 200_000, 1)))
            assert position == duration

    def test_same_position_in_command(self, recorder: FrameRecorder) -> None:
        position, _, _ = self.read_status(recorder.anonymize(self.make_status(40_000, 200_000, 1)))
        command = get_object(recorder.anonymize(json.dumps({'position_ms': 40_000})))

        assert command['position_ms'] == position

    def test_position_without_duration(self, recorder: FrameRecorder) -> None:
        frame = get_object(recorder.anonymize(json.dumps({'position_ms': 40_000})))

        assert 0 < int(str(frame['position_ms'])) < 60_000

    def test_many_positions(self, recorder: FrameRecorder) -> None:
        statuses = [
            self.read_status(recorder.anonymize(self.make_status(value, 9_000, 1))) for value in range(1, 9_000)
        ]

        assert [status[0] for status in statuses] == sorted(status[0] for status in statuses)
        assert all(0 < status[0] <= status[1] for status in statuses)

    @pytest.mark.parametrize(
        ('first', 'second'),
        [
            ([5_000, 5_001, 5_002], [1_000, 900_000, 1_600_000_000_000]),
            ([3_000, 1_000, 2_000], [1_600_000_000_000, 7, 1_599_999_999_999]),
        ],
    )
    def test_only_order_of_time_is_kept(self, tmp_path: Path, first: List[int], second: List[int]) -> None:
        recorders = FrameRecorder(tmp_path / 'first.jsonl'), FrameRecorder(tmp_path / 'second.jsonl')

        assert self.get_times(recorders[0], first) == self.get_times(recorders[1], second)

    @pytest.mark.parametrize('kind', ['ascending', 'descending', 'late'])
    def test_order_of_time(self, recorder: FrameRecorder, kind: str) -> None:
        values = {
            'ascending': list(range(1, 501)),
            'descending': list(range(500, 0, -1)),
            'late': [1, 10_000, *range(2, 501)],
        }[kind]
        times = self.get_times(recorder, values)

        assert [times[index] for index in sorted(range(len(values)), key=values.__getitem__)] == sorted(times)
        assert len(set(times)) == len(set(values))
        assert self.get_times(recorder, values) == times
        assert min(times) > 0

    @pytest.mark.parametrize('skew_ms', [-60_000, -10_000, 10_000, 60_000])
    def test_unsynchronized_clocks(self, recorder: FrameRecorder, skew_ms: int) -> None:
        rng = random.Random(3)  # noqa: S311
        now_ms = 1_600_000_000_000
        queue_ms, status_ms = now_ms - 2_000_000, now_ms - 1_000_000
        written: Dict[int, int] = {}

        for _ in range(1_000):
            now_ms += rng.randrange(50, 3_000)
            queue_ms = now_ms + skew_ms if rng.random() < 0.3 else queue_ms
            status_ms = now_ms + rng.choice((0, skew_ms)) - rng.randrange(300) if rng.random() < 0.5 else status_ms
            values = [now_ms, queue_ms, status_ms]
            frame = recorder.anonymize(json.dumps([{'timestamp_ms': value} for value in values]))
            assert isinstance(frame, list)
            written.update(zip(values, (int(str(get_object(item)['timestamp_ms'])) for item in frame)))

        times = [written[value] for value in sorted(written)]
        assert all(earlier < later for earlier, later in zip(times, times[1:]))

    def test_time_fits_in_int64(self, recorder: FrameRecorder) -> None:
        assert max(self.get_times(recorder, list(range(1, 10_001)))) < 2**63

    def test_order_of_time_in_frame(self, recorder: FrameRecorder) -> None:
        rng = random.Random(2)  # noqa: S311
        values = [rng.randrange(1, 10**12) for _ in range(500)]
        frame = get_object(recorder.anonymize(json.dumps({'items': [{'timestamp_ms': value} for value in values]})))
        items = next(iter(frame.values()))

        assert isinstance(items, list)
        times = [int(str(get_object(item)['timestamp_ms'])) for item in items]
        assert [times[index] for index in sorted(range(500), key=values.__getitem__)] == sorted(times)
        assert len(set(times)) == 500

    def test_no_room_for_time(self, recorder: FrameRecorder) -> None:
        with pytest.raises(ValueError, match='порядок'):
            _ = self.get_times(recorder, [1, 100_000, *range(2, 50_000)])


class TestDetails:
    @pytest.mark.parametrize(
        ('name', 'value', 'expected'),
        [
            ('ynison-backoff-millis', '0:1000:5000:30000', '0:1000:5000:30000'),
            ('ynison-backoff-millis', '1234:5678', '0:1000:5000:30000'),
            ('ynison-backoff-millis', '87654321:1', '0:1000:5000:30000'),
            ('ynison-go-away-for-seconds', '3600', '3600'),
            ('ynison-go-away-for-seconds', '0', '0'),
            ('ynison-go-away-for-seconds', '4321', '3600'),
            ('ynison-go-away-for-seconds', 4321, 3600),
        ],
    )
    def test_delays(self, recorder: FrameRecorder, name: str, value: JSONType, expected: JSONType) -> None:
        frame = recorder.anonymize(json.dumps({'error': {'details': {name: value}}}))

        assert get_object(frame, 'error', 'details') == {name: expected}

    @pytest.mark.parametrize('name', ['ynison-backoff-millis', 'ynison-go-away-for-seconds'])
    def test_text_instead_of_delay(self, recorder: FrameRecorder, name: str) -> None:
        frame = recorder.anonymize(json.dumps({'error': {'details': {name: 'bait'}}}))

        assert str(get_object(frame, 'error', 'details')[name]).startswith(f'{name}-')


@pytest.mark.skipif(sys.platform == 'win32', reason='В Windows нет прав POSIX')
class TestPermissions:
    def test_new_file(self, tmp_path: Path) -> None:
        path = tmp_path / 'frames.jsonl'
        FrameRecorder(path).record_request('{}')

        assert stat.S_IMODE(path.stat().st_mode) == 0o600

    def test_existing_file(self, tmp_path: Path) -> None:
        path = tmp_path / 'frames.jsonl'
        _ = path.write_text('{}\n', encoding='UTF-8')
        path.chmod(0o644)
        FrameRecorder(path).record_request('{}')

        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert len(path.read_text(encoding='UTF-8').splitlines()) == 2


class TestReplay:
    def test_v1_session(self, tmp_path: Path) -> None:
        path = tmp_path / 'frames.jsonl'
        shared = SharedState(
            make_state(queue=make_queue(4), status=make_playing_status(progress_ms=1000, paused=False))
        )
        server = FakeYnisonServer()
        server.default_state_script = shared.script
        client = server.patch_client(YnisonClient('secret-token', device_id=CLIENT_DEVICE_ID))
        client.record_frames(FrameRecorder(path))

        with client.session():
            client.next_track()
            wait_until(lambda: client.state.player_state.player_queue.current_playable_index == 1)
            client.pause()
            wait_until(lambda: client.state.player_state.status.paused)
        server.close()

        replayed = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)
        states: List[ynison_state.PutYnisonStateResponse] = []
        for line in path.read_text(encoding='UTF-8').splitlines():
            entry = get_object(json.loads(line))
            if entry['direction'] == 'response':
                states.append(replayed._parse_state_frame(json.dumps(entry['frame'])))

        queues = [state.player_state.player_queue for state in states]
        assert queues[0].current_playable_index == 0
        assert (queues[-1].current_playable_index, states[-1].player_state.status.paused) == (1, True)
        assert {tuple(item.playable_id for item in queue.playable_list) for queue in queues} == {
            tuple(item.playable_id for item in queues[0].playable_list)
        }
        assert len({item.playable_id for item in queues[0].playable_list}) == 4

    def test_v2_frame(self, recorder: FrameRecorder) -> None:
        source = v2.PutYnisonStateResponse(full_state=make_v2_state(), rid='fake').to_dict()
        original = V2Adapter().decode(json.loads(json.dumps(source)), 0)
        replayed = V2Adapter().decode(dict(get_object(recorder.anonymize(json.dumps(source)))), 0)

        assert original.queue is not None
        assert original.status is not None
        assert replayed.queue is not None
        assert replayed.status is not None
        assert replayed.devices is not None
        assert replayed.queue.type is original.queue.type
        assert replayed.queue.current_index == original.queue.current_index
        assert len(replayed.queue.items) == len(original.queue.items)
        assert replayed.status.paused is original.status.paused
        assert replayed.active_device_id == replayed.devices[0].id

    @pytest.mark.parametrize('skew_ms', [0, 60_000])
    def test_v1_position_and_versions(self, recorder: FrameRecorder, skew_ms: int) -> None:
        adapter = V1Adapter()
        versions: List[int] = []

        for index in range(100):
            now_ms = 1_600_000_000_000 + index * 1_000
            status = make_playing_status(progress_ms=index * 1_000, paused=False)
            status.version.timestamp_ms = now_ms - 100 + skew_ms
            state = make_state(queue=make_queue(4), status=status)
            state.timestamp_ms = now_ms
            frame = recorder.anonymize(json.dumps(state.to_dict()))
            update = adapter.decode(dict(get_object(frame)), now_ms)
            assert update.status is not None
            assert update.status.version is not None
            assert 0 <= update.status.position_ms <= update.status.duration_ms
            versions.append(update.status.version.timestamp_ms)

        assert versions == sorted(set(versions))

    def test_v2_position_and_versions(self, recorder: FrameRecorder) -> None:
        adapter = V2Adapter()
        versions: List[int] = []

        for index in range(100):
            state = make_v2_state()
            assert state.player_state is not None
            assert state.player_state.state is not None
            assert state.player_state.state.playing_status is not None
            state.player_state.state.playing_status.progress_ms = index * 1_000
            state.player_state.version = v2.PlayerStateVersion(
                revision=f'fake-{index}', action_timestamp_ms=1_600_000_000_000 + index * 1_000
            )
            response = v2.PutYnisonStateResponse(full_state=state, rid='fake')
            update = adapter.decode(dict(get_object(recorder.anonymize(json.dumps(response.to_dict())))), 0)
            assert update.status is not None
            assert update.status.version is not None
            assert 0 <= update.status.position_ms <= update.status.duration_ms
            versions.append(update.status.version.timestamp_ms)

        assert versions == sorted(set(versions))
