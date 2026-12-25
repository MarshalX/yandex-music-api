"""Проверки на последовательностях фреймов Ynison.

Все значения в файлах выдуманы.
"""

import json
from itertools import takewhile
from pathlib import Path
from typing import TYPE_CHECKING, Dict, Iterator, List, NamedTuple, Optional, Tuple, Type, Union

import pytest
from typing_extensions import TypeGuard

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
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
)
from yandex_music.ynison._core.events import SessionEvents
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.session import PlayerSession
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison._protocol.v2 import V2Adapter
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import (
    DeviceProfile,
    PlaybackState,
    Queue,
    QueueItem,
    RepeatMode,
    Source,
    SourceType,
)

from .ynison_fake_server_v2 import SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler

if TYPE_CHECKING:
    from yandex_music.exceptions import YnisonError

Frame = Dict[str, object]
AdapterT = Union[V1Adapter, V2Adapter]

FRAMES_DIR = Path(__file__).parent / 'ynison_frames'
START_MS = 1_700_000_000_000
OBSERVER_ID = 'observer'
ALBUM_TYPE = 'UNKNOWN'
UNKNOWN_ATTRIBUTES = ('_unknown_values', '_unknown_fields', '_unknown_enum_values')
DEFAULTS: Tuple[object, ...] = ('', '0', 0, [], 'BASED_ON_ENTITY_BY_DEFAULT', 'ONLINE_BY_DEFAULT')


class Summary(NamedTuple):
    """Краткий вид состояния после полученного фрейма."""

    queue_size: int
    current_index: int
    is_paused: bool
    position_ms: int


V1_STATES = [
    (False, Summary(3, 2, True, 0)),
    (True, Summary(2, 0, True, 0)),
    (True, Summary(2, 1, True, 0)),
    (True, Summary(3, 2, True, 0)),
    (False, Summary(3, 2, True, 0)),
    (True, Summary(6, 0, True, 0)),
    (True, Summary(6, 0, False, 0)),
    (True, Summary(6, 0, False, 81159)),
    (True, Summary(6, 0, True, 121738)),
    (True, Summary(6, 0, True, 121897)),
    (True, Summary(6, 2, False, 135504)),
    (True, Summary(6, 2, False, 135857)),
    (True, Summary(7, 2, False, 136208)),
    (True, Summary(6, 3, False, 216902)),
    (True, Summary(6, 3, True, 217183)),
    (False, Summary(6, 3, True, 217183)),
]
V2_STATES = [
    (False, Summary(0, -1, True, 0)),
    (True, Summary(0, -1, True, 0)),
    (False, Summary(3, 2, True, 0)),
    (True, Summary(3, 2, True, 0)),
    (False, Summary(150, 75, True, 0)),
    (True, Summary(6, 3, False, 0)),
    (False, Summary(6, 3, True, 185817)),
]
FORWARDED_COMMANDS = [
    PlayCommand(),
    PauseCommand(),
    SeekCommand(185818),
    PlayIndexCommand(1),
    NextTrackCommand(),
    PreviousTrackCommand(force=True),
    SetShuffleCommand(True),
    SetShuffleCommand(False),
    SetRepeatCommand(RepeatMode.ONE),
    SetRepeatCommand(RepeatMode.ALL),
    AddTracksCommand,
    MoveItemCommand(6, 0),
    RemoveItemsCommand((0,)),
    PlayIndexCommand(3),
]


def is_list(value: object) -> TypeGuard[List[object]]:
    return isinstance(value, list)


def is_object(value: object) -> TypeGuard[Frame]:
    return isinstance(value, dict)


def load_frames(name: str) -> List[Tuple[str, Frame]]:
    lines = (FRAMES_DIR / f'{name}.jsonl').read_text(encoding='UTF-8').splitlines()
    records = [json.loads(line) for line in lines]

    return [(record['direction'], record['frame']) for record in records]


V1_FRAMES = load_frames('v1')
V2_FRAMES = load_frames('v2')
V1_RESPONSES = [frame for direction, frame in V1_FRAMES if direction == 'response']
V2_RESPONSES = [frame for direction, frame in V2_FRAMES if direction == 'response']
V2_STATE_RESPONSES = [frame for frame in V2_RESPONSES if 'forwarded_player_command' not in frame]
FORWARDED_INDICES = [index for index, (_, frame) in enumerate(V2_FRAMES) if 'forwarded_player_command' in frame]


def parse_v1(direction: str, frame: Frame) -> ynison_state.YnisonMessage:
    if direction == 'request':
        return ynison_state.PutYnisonStateRequest().from_dict(frame)

    return ynison_state.PutYnisonStateResponse().from_dict(frame)


def parse_v2(direction: str, frame: Frame) -> v2.YnisonV2Message:
    if direction == 'request':
        return v2.PutYnisonStateRequest.from_dict(frame)

    return v2.PutYnisonStateResponse.from_dict(frame)


def iter_unknown(value: object) -> Iterator[Tuple[str, object]]:
    """Находит в сообщении и во вложенных сообщениях всё, что неизвестно библиотеке."""
    if is_list(value):
        for item in value:
            yield from iter_unknown(item)
    elif isinstance(value, (ynison_state.YnisonMessage, v2.YnisonV2Message)):
        for name, item in vars(value).items():
            if name in UNKNOWN_ATTRIBUTES and item:
                yield type(value).__name__, item
            yield from iter_unknown(item)


def iter_differences(before: object, after: object, path: str = '') -> Iterator[str]:
    """Сравнивает JSON без учёта регистра ключей. Пропуск значения по умолчанию различием не считается."""
    if is_object(before) and is_object(after):
        old = {key.replace('_', '').lower(): value for key, value in before.items()}
        new = {key.replace('_', '').lower(): value for key, value in after.items()}
        yield from (f'{path}.{key}: лишнее' for key in new.keys() - old.keys())
        for key, value in old.items():
            if key in new:
                yield from iter_differences(value, new[key], f'{path}.{key}')
            elif value not in DEFAULTS:
                yield f'{path}.{key}: потеряно'
    elif is_list(before) and is_list(after) and len(before) == len(after):
        for index, (old_item, new_item) in enumerate(zip(before, after)):
            yield from iter_differences(old_item, new_item, f'{path}[{index}]')
    elif before != after:
        yield f'{path}: {before!r} -> {after!r}'


def iter_timestamps(value: object) -> Iterator[int]:
    if is_list(value):
        for item in value:
            yield from iter_timestamps(item)
    elif is_object(value):
        for key, item in value.items():
            if key in {'timestamp_ms', 'action_timestamp_ms'}:
                yield int(str(item))
            yield from iter_timestamps(item)


def summarize(state: PlaybackState) -> Summary:
    return Summary(
        queue_size=len(state.queue.items),
        current_index=state.queue.current_index,
        is_paused=state.status.paused,
        position_ms=state.status.position_ms,
    )


def get_track_ids(queue: Queue) -> List[str]:
    return [item.id for item in queue.items]


class Player:
    """Сессия, которая получает фреймы из файлов."""

    def __init__(self, adapter: AdapterT, device_id: str) -> None:
        self.adapter = adapter
        self.now_ms = START_MS
        self.handler = RecordingHandler()
        self.errors: List[YnisonError] = []
        self.sent: List[Frame] = []

        events = SessionEvents()
        events.error.listeners.append(self.errors.append)
        is_player = device_id != OBSERVER_ID
        self.session = PlayerSession(
            adapter,
            device_id,
            DeviceProfile('Test Player', can_be_player=is_player, volume=0.5),
            events,
            handler=self.handler if is_player else None,
            clock=lambda: self.now_ms,
        )
        self.run(self.session.start())
        _ = self.connect()

    def connect(self) -> Frame:
        payloads = self.session.connect()

        frame: Frame = json.loads(json.dumps(payloads[0]))

        return frame

    def run(self, output: SessionOutput) -> None:
        for call in output.calls:
            _ = call.invoke()
            self.session.finish_call(call)
        self.sent.extend(json.loads(json.dumps(payload)) for payload in output.payloads)

    def receive(self, frame: Frame) -> None:
        self.now_ms = max([self.now_ms, *iter_timestamps(frame)])
        self.run(self.session.receive(self.adapter.decode(frame, self.now_ms)))

    def execute(self, command: Command) -> None:
        self.run(self.session.execute(command))

    def replay(self, frames: List[Frame]) -> List[Tuple[bool, Summary]]:
        states: List[Tuple[bool, Summary]] = []
        for frame in frames:
            self.receive(frame)
            states.append((self.session.is_active, summarize(self.session.state)))

        return states


def get_v1_device_id() -> str:
    request = ynison_state.PutYnisonStateRequest().from_dict(V1_FRAMES[0][1])

    return request.update_full_state.device.info.device_id


def get_v2_device_id() -> str:
    command = v2.PutYnisonStateRequest.from_dict(V2_FRAMES[0][1]).connect_command
    assert command is not None
    assert command.device_snapshot is not None
    assert command.device_snapshot.info is not None

    return command.device_snapshot.info.device_id


def make_shared_state(frames: List[Tuple[str, Frame]]) -> SharedStateV2:
    """Собирает состояние сервера из отправленных ему запросов."""
    shared = SharedStateV2(make_v2_state())
    for direction, frame in frames:
        if direction == 'request':
            _ = shared.apply(v2.PutYnisonStateRequest.from_dict(frame))

    return shared


def decode_shared_state(shared: SharedStateV2) -> PlaybackState:
    observer = Player(V2Adapter(), OBSERVER_ID)
    observer.receive(dict(shared.make_active_device_update().to_dict()))

    return observer.session.state


@pytest.mark.parametrize(('direction', 'frame'), V1_FRAMES)
class TestV1Models:
    def test_everything_is_known(self, direction: str, frame: Frame) -> None:
        assert list(iter_unknown(parse_v1(direction, frame))) == []

    def test_nothing_is_lost(self, direction: str, frame: Frame) -> None:
        result = parse_v1(direction, frame).to_dict()

        assert list(iter_differences(frame, result)) == []


@pytest.mark.parametrize(('direction', 'frame'), V2_FRAMES)
class TestV2Models:
    def test_everything_is_known(self, direction: str, frame: Frame) -> None:
        assert list(iter_unknown(parse_v2(direction, frame))) == []

    def test_nothing_is_lost(self, direction: str, frame: Frame) -> None:
        assert parse_v2(direction, frame).to_dict() == frame


class TestChecks:
    """Сами проверки замечают неизвестное и потерянное."""

    @pytest.mark.parametrize('message_class', [ynison_state.PutYnisonStateResponse, v2.PutYnisonStateResponse])
    def test_unknown_field_is_found(
        self, message_class: Type[Union[ynison_state.PutYnisonStateResponse, v2.PutYnisonStateResponse]]
    ) -> None:
        message = message_class().from_dict({'devices': [{'novel': 1}], 'full_state': {'novel': 1}})

        assert len(list(iter_unknown(message))) > 0

    def test_loss_is_found(self) -> None:
        before = {'some_items': [{'id': '1', 'title': 'a'}], 'paused': False}

        assert list(iter_differences(before, {'someItems': [{'id': '1'}]})) == ['.someitems[0].title: потеряно']
        assert list(iter_differences(before, {'someItems': [{'id': '2', 'title': 'a'}]})) == [
            ".someitems[0].id: '1' -> '2'"
        ]


class TestReplay:
    def test_v1_player(self) -> None:
        player = Player(V1Adapter(), get_v1_device_id())

        assert player.replay(V1_RESPONSES) == V1_STATES
        assert player.errors == []
        assert player.sent == []

    def test_v1_player_calls(self) -> None:
        player = Player(V1Adapter(), get_v1_device_id())
        _ = player.replay(V1_RESPONSES[:9])
        names = [call[0] for call in player.handler.calls if call[0] != 'volume']

        assert names == ['load', 'load', 'load', 'stop', 'load', 'play', 'seek', 'seek', 'pause']

    def test_v1_observer(self) -> None:
        observer = Player(V1Adapter(), OBSERVER_ID)

        assert observer.replay(V1_RESPONSES) == [(False, summary) for _, summary in V1_STATES]
        assert observer.errors == []

    def test_v1_shuffle(self) -> None:
        observer = Player(V1Adapter(), OBSERVER_ID)
        is_shuffled: List[bool] = []
        for frame in V1_RESPONSES[10:13]:
            observer.receive(frame)
            is_shuffled.append(observer.session.state.queue.is_shuffled)

        assert is_shuffled == [True, False, False]

    def test_v2_player(self) -> None:
        player = Player(V2Adapter(), get_v2_device_id())

        assert player.replay(V2_STATE_RESPONSES) == V2_STATES
        assert player.errors == []

    def test_v2_observer(self) -> None:
        observer = Player(V2Adapter(), OBSERVER_ID)

        assert observer.replay(V2_STATE_RESPONSES) == [(False, summary) for _, summary in V2_STATES]
        assert observer.errors == []


class TestReconnect:
    def test_v1(self) -> None:
        player = Player(V1Adapter(), get_v1_device_id())
        _ = player.replay(V1_RESPONSES[:14])
        player.run(player.session.lose_connection())

        expected = ynison_state.PutYnisonStateRequest().from_dict(V1_FRAMES[26][1]).update_full_state
        sent = ynison_state.PutYnisonStateRequest().from_dict(player.connect()).update_full_state

        assert expected.is_currently_active
        assert sent.is_currently_active
        assert sent.player_state.status.paused is expected.player_state.status.paused is False
        assert sent.player_state.player_queue.current_playable_index == 3
        assert expected.player_state.player_queue.current_playable_index == 3
        assert [item.playable_id for item in sent.player_state.player_queue.playable_list] == [
            item.playable_id for item in expected.player_state.player_queue.playable_list
        ]

    def test_v2(self) -> None:
        player = Player(V2Adapter(), get_v2_device_id())
        _ = player.replay(V2_STATE_RESPONSES[:6])
        player.run(player.session.lose_connection())

        index = len(list(takewhile(lambda item: item[1] != V2_STATE_RESPONSES[5], V2_FRAMES))) - 1
        expected = v2.PutYnisonStateRequest.from_dict(V2_FRAMES[index][1]).connect_command
        sent = v2.PutYnisonStateRequest.from_dict(player.connect()).connect_command

        assert expected is not None
        assert sent is not None
        assert expected.device_snapshot is not None
        assert sent.device_snapshot is not None
        assert expected.device_snapshot.is_currently_active
        assert sent.device_snapshot.is_currently_active
        assert expected.player_state_snapshot is not None
        assert sent.player_state_snapshot is not None
        assert get_v2_track_ids(sent.player_state_snapshot) == get_v2_track_ids(expected.player_state_snapshot)


def get_v2_track_ids(snapshot: v2.PlayerStateSnapshot) -> List[Optional[v2.Track]]:
    assert snapshot.state is not None
    assert snapshot.state.queue is not None
    assert snapshot.state.queue.wave_queue is not None

    return [item.track for item in snapshot.state.queue.wave_queue.playable_list]


class TestForwardedCommands:
    def test_all_commands_are_covered(self) -> None:
        assert len(FORWARDED_INDICES) == len(FORWARDED_COMMANDS)

    @pytest.mark.parametrize(('index', 'expected'), list(zip(FORWARDED_INDICES, FORWARDED_COMMANDS)))
    def test_command_is_decoded(self, index: int, expected: Union[Command, Type[Command]]) -> None:
        update = V2Adapter().decode(V2_FRAMES[index][1], START_MS)

        assert update.expected_revision.startswith('revision-')
        if isinstance(expected, type):
            assert isinstance(update.command, expected)
        else:
            assert update.command == expected

    def test_added_tracks(self) -> None:
        index = FORWARDED_INDICES[FORWARDED_COMMANDS.index(AddTracksCommand)]
        command = V2Adapter().decode(V2_FRAMES[index][1], START_MS).command

        assert isinstance(command, AddTracksCommand)
        assert len(command.items) == 1
        assert command.at is None
        assert command.source is not None
        assert command.source.type is SourceType.ALBUM
        assert command.source.id == command.items[0].album_id

    @pytest.mark.parametrize('index', FORWARDED_INDICES)
    def test_player_answers_as_in_frames(self, index: int) -> None:
        shared = make_shared_state(V2_FRAMES[:index])
        player = Player(V2Adapter(), get_v2_device_id())
        player.receive(dict(shared.make_active_device_update().to_dict()))
        assert player.session.is_active

        player.receive(V2_FRAMES[index][1])
        assert player.errors == []
        assert len(player.sent) == 1

        _ = shared.apply(v2.PutYnisonStateRequest.from_dict(player.sent[0]))
        actual = decode_shared_state(shared)
        expected = decode_shared_state(make_shared_state(V2_FRAMES[: index + 2]))

        played_position_ms = summarize(actual).position_ms
        assert summarize(actual) == summarize(expected)._replace(position_ms=played_position_ms)
        if isinstance(V2Adapter().decode(V2_FRAMES[index][1], START_MS).command, SeekCommand):
            assert actual.status.position_ms == expected.status.position_ms == 185818
        assert get_track_ids(actual.queue) == get_track_ids(expected.queue)
        assert actual.queue.is_shuffled is expected.queue.is_shuffled
        assert actual.queue.repeat_mode is expected.queue.repeat_mode


def iter_album_ids(value: object) -> Iterator[Frame]:
    if is_list(value):
        for item in value:
            yield from iter_album_ids(item)
    elif is_object(value):
        for key, item in value.items():
            if key == 'albumId' and is_object(item):
                yield item
            yield from iter_album_ids(item)


class TestAlbumType:
    def test_received_value_is_returned(self) -> None:
        player = Player(V1Adapter(), get_v1_device_id())
        _ = player.replay(V1_RESPONSES[:7])
        player.execute(NextTrackCommand())

        assert [album['albumType'] for album in iter_album_ids(player.sent)] == [ALBUM_TYPE]

    def test_own_queue_has_no_type(self) -> None:
        player = Player(V1Adapter(), get_v1_device_id())
        _ = player.replay(V1_RESPONSES[:1])
        source = Source(type=SourceType.ALBUM, id='1')
        player.execute(PlayQueueCommand(Queue.from_items((QueueItem(id='2', source=source),))))

        assert list(iter_album_ids(player.sent)) == [{'id': '1'}]

    def test_default(self) -> None:
        album = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsAlbumId(id='1')

        assert album.album_type == ''
        assert album.to_dict() == {'id': '1'}
