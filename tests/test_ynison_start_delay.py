"""Запуск своей очереди, когда сервер отвечает не сразу."""

import json
import time
from typing import Callable, Iterator, List, Union

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.ynison import messages
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import ConnectionState, Queue, QueueItem

from .ynison_backends import Backend, V1Backend, V2Backend, make_protocol_player, make_shared_v1
from .ynison_drivers import Driver
from .ynison_fake_server import SharedState, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2, SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler

DELAY_SEC = 0.8
POSITION_MS = 30_000
TOLERANCE_MS = 400
QUEUE = Queue.from_items((QueueItem(id='new', duration_ms=200_000), QueueItem(id='next')))
UNKNOWN_COMMAND = json.dumps({'rid': 'fake', 'forwarded_player_command': {'future_command': {'value': 1}}})


@pytest.fixture(params=['v1', 'v2'])
def protocol(request: pytest.FixtureRequest) -> ProtocolName:
    return 'v1' if request.param == 'v1' else 'v2'


@pytest.fixture
def shared(protocol: ProtocolName) -> Union[SharedState, SharedStateV2]:
    return make_shared_v1() if protocol == 'v1' else SharedStateV2(make_v2_state())


@pytest.fixture
def server(shared: Union[SharedState, SharedStateV2]) -> Iterator[FakeYnisonServerV2]:
    fake = FakeYnisonServerV2(SharedStateV2(make_v2_state()).script)
    if isinstance(shared, SharedStateV2):
        fake.v2_script = shared.script
    else:
        fake.default_state_script = shared.script
    yield fake
    fake.close()


@pytest.fixture
def backend(shared: Union[SharedState, SharedStateV2], server: FakeYnisonServerV2) -> Backend:
    return V2Backend(server, shared) if isinstance(shared, SharedStateV2) else V1Backend(server, shared)


@pytest.fixture
def handler() -> RecordingHandler:
    return RecordingHandler()


@pytest.fixture(params=['sync', 'async'])
def player(
    request: pytest.FixtureRequest,
    protocol: ProtocolName,
    server: FakeYnisonServerV2,
    backend: Backend,
    handler: RecordingHandler,
) -> Iterator[Driver]:
    driver = make_protocol_player(str(request.param), server, handler, protocol)
    backend.set_active(None, notify=False)
    driver.start()
    wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
    yield driver
    driver.close()


@pytest.fixture
def before_answer(
    shared: Union[SharedState, SharedStateV2], player: Driver, monkeypatch: pytest.MonkeyPatch
) -> List[Callable[[], None]]:
    """Задерживает ответы сервера. Действия из списка выполняются до задержки."""
    assert player.client.connection_state is ConnectionState.PASSIVE
    actions: List[Callable[[], None]] = []

    def wait() -> None:
        while len(actions) > 0:
            actions.pop(0)()
        time.sleep(DELAY_SEC)

    if isinstance(shared, SharedStateV2):
        apply_v2 = shared.apply

        def slow_apply_v2(request: v2.PutYnisonStateRequest) -> List[v2.PutYnisonStateResponse]:
            wait()

            return apply_v2(request)

        monkeypatch.setattr(shared, 'apply', slow_apply_v2)
    else:
        apply_v1 = shared.apply

        def slow_apply_v1(request: ynison_state.PutYnisonStateRequest) -> None:
            wait()
            apply_v1(request)

        monkeypatch.setattr(shared, 'apply', slow_apply_v1)

    return actions


def get_server_position(shared: Union[SharedState, SharedStateV2]) -> int:
    """Возвращает позицию, которую сейчас показывают другие устройства."""
    if isinstance(shared, SharedStateV2):
        assert shared.state.player_state is not None
        assert shared.state.player_state.version is not None

        return (
            shared.status.progress_ms + messages.get_timestamp() - shared.state.player_state.version.action_timestamp_ms
        )

    status = shared.state.player_state.status

    return status.progress_ms + messages.get_timestamp() - status.version.timestamp_ms


@pytest.mark.usefixtures('before_answer')
def test_requested_position(
    player: Driver, shared: Union[SharedState, SharedStateV2], backend: Backend, handler: RecordingHandler
) -> None:
    player.call('play_queue', QUEUE, POSITION_MS)
    wait_until(lambda: len(handler.calls) > 0)
    started_at_ms = messages.get_timestamp()
    wait_until(lambda: backend.track_ids == ['new', 'next'])

    assert handler.calls == [('load', 'new', POSITION_MS, False)]

    wait_until(
        lambda: (
            abs(get_server_position(shared) - POSITION_MS - (messages.get_timestamp() - started_at_ms)) < TOLERANCE_MS
        )
    )
    local_ms = player.client.playback_state.status.get_position_ms()
    assert abs(local_ms - get_server_position(shared)) < TOLERANCE_MS


@pytest.mark.usefixtures('before_answer')
def test_pause_before_answer(player: Driver, handler: RecordingHandler) -> None:
    player.call('play_queue', QUEUE, POSITION_MS)
    time.sleep(DELAY_SEC / 4)
    player.call('pause')
    wait_until(lambda: len(handler.calls) > 0)

    assert handler.calls == [('load', 'new', POSITION_MS, True)]


@pytest.mark.usefixtures('before_answer')
@pytest.mark.parametrize('protocol', ['v1'], indirect=True)
@pytest.mark.parametrize(
    ('action', 'args', 'track_id'),
    [('next_track', [], 'next'), ('play_index', [1], 'next'), ('play_index', [0], 'new')],
)
def test_other_track_before_answer(
    player: Driver, handler: RecordingHandler, action: str, args: List[int], track_id: str
) -> None:
    player.call('play_queue', QUEUE, POSITION_MS)
    player.call(action, *args)
    wait_until(lambda: len(handler.calls) > 0)

    assert handler.calls == [('load', track_id, 0, False)]


@pytest.mark.parametrize('frame', ['{"playerState": 5', UNKNOWN_COMMAND])
@pytest.mark.parametrize('actions', [('play_queue',), ('activate', 'play_queue')])
def test_broken_frame_keeps_start(
    player: Driver,
    server: FakeYnisonServerV2,
    handler: RecordingHandler,
    before_answer: List[Callable[[], None]],
    frame: str,
    actions: List[str],
) -> None:
    errors: List[Exception] = []
    _ = player.client.on_error(errors.append)
    before_answer.append(lambda: server.push(frame))
    for action in actions:
        player.call(action, *([QUEUE] if action == 'play_queue' else []))
    wait_until(lambda: any(call[:2] == ('load', 'new') for call in handler.calls))

    assert player.client.connection_state is ConnectionState.ACTIVE
    assert all('Устройство не стало активным' not in str(error) for error in errors)
