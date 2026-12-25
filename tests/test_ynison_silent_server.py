"""Сервер не отвечает на запросы активности: сроки проверяются и при вызовах приложения."""

from typing import Iterator, List, Type

import pytest

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonError,
    YnisonNoActiveDeviceError,
    YnisonQueueBoundaryError,
    YnisonTimeoutError,
)
from yandex_music.ynison._core.commands import Command, NextTrackCommand, PauseCommand, PlayCommand, PlayQueueCommand
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._protocol.base import Payload
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import ConnectionState, Queue, QueueItem

from .test_ynison_session_v2 import Harness
from .ynison_backends import Backend, V1Backend, V2Backend, make_protocol_player, make_shared_v1
from .ynison_drivers import Driver
from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2, SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler

ACTIVITY_TIMEOUT_MS = 5000
TAKEOVER_TIMEOUT_MS = 10_000
OLD_QUEUE = Queue.from_items((QueueItem(id='old'),))
NEW_QUEUE = Queue.from_items((QueueItem(id='new'),))


class Silence:
    """Прячет от плеера ответы сервера, переводит часы и считает запросы активности."""

    def __init__(self, player: Driver, monkeypatch: pytest.MonkeyPatch) -> None:
        self.requests: List[Payload] = []
        self.errors: List[Exception] = []
        self.hidden_count = 0
        self._offset_ms = 0
        self._session = player.client._session
        clock = self._session._clock
        receive = self._session.receive
        dump_payload = player.client._dump_payload

        def hide(update: ServerUpdate) -> SessionOutput:
            if update == ServerUpdate():
                return receive(update)
            self.hidden_count += 1

            return SessionOutput()

        def record(payload: Payload) -> str:
            if 'updateActiveDevice' in payload or 'active_device_command' in payload:
                self.requests.append(payload)

            return dump_payload(payload)

        monkeypatch.setattr(self._session, '_clock', lambda: clock() + self._offset_ms)
        monkeypatch.setattr(self._session, 'receive', hide)
        monkeypatch.setattr(player.client, '_dump_payload', record)
        _ = player.client.on_error(self.errors.append)

    def wait(self, delta_ms: int) -> None:
        self._offset_ms += delta_ms


@pytest.fixture(params=['v1', 'v2'])
def protocol(request: pytest.FixtureRequest) -> ProtocolName:
    return 'v1' if request.param == 'v1' else 'v2'


@pytest.fixture
def shared_v2() -> SharedStateV2:
    return SharedStateV2(make_v2_state())


@pytest.fixture
def server(shared_v2: SharedStateV2) -> Iterator[FakeYnisonServerV2]:
    fake = FakeYnisonServerV2(shared_v2.script)
    yield fake
    fake.close()


@pytest.fixture
def backend(protocol: ProtocolName, server: FakeYnisonServerV2, shared_v2: SharedStateV2) -> Backend:
    if protocol == 'v2':
        return V2Backend(server, shared_v2)

    shared = make_shared_v1()
    server.default_state_script = shared.script

    return V1Backend(server, shared)


@pytest.fixture
def handler() -> RecordingHandler:
    return RecordingHandler()


@pytest.fixture(params=['sync', 'async'])
def passive(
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
def active(passive: Driver, handler: RecordingHandler) -> Driver:
    passive.call('play_queue', OLD_QUEUE)
    wait_until(lambda: passive.client.connection_state is ConnectionState.ACTIVE)
    wait_until(lambda: [call[:2] for call in handler.calls] == [('load', 'old')])

    return passive


@pytest.mark.parametrize('action', ['release', 'activate'])
def test_release_is_not_answered(active: Driver, monkeypatch: pytest.MonkeyPatch, action: str) -> None:
    silence = Silence(active, monkeypatch)
    active.call('release')
    active.call('release')
    assert len(silence.requests) == 1

    silence.wait(ACTIVITY_TIMEOUT_MS)
    active.call(action)

    assert len(silence.requests) == 2
    wait_until(lambda: [type(error) for error in silence.errors] == [YnisonTimeoutError])


def test_play_and_pause_after_release(
    active: Driver, handler: RecordingHandler, monkeypatch: pytest.MonkeyPatch
) -> None:
    silence = Silence(active, monkeypatch)
    active.call('release')
    wait_until(lambda: handler.calls[-1:] == [('pause',)])
    active.call('play')
    assert active.client.playback_state.status.paused

    silence.wait(ACTIVITY_TIMEOUT_MS)
    active.call('play')
    wait_until(lambda: handler.calls[-1:] == [('play',)])
    assert not active.client.playback_state.status.paused

    active.call('pause')
    wait_until(lambda: handler.calls[-1:] == [('pause',)])
    assert active.client.playback_state.status.paused
    assert len(silence.requests) == 1


def test_queue_after_release(active: Driver, handler: RecordingHandler, monkeypatch: pytest.MonkeyPatch) -> None:
    silence = Silence(active, monkeypatch)
    active.call('release')
    silence.wait(ACTIVITY_TIMEOUT_MS)
    active.call('play_queue', NEW_QUEUE)

    wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', 'new')])
    assert len(silence.requests) == 2


@pytest.mark.parametrize('action', ['release', 'activate'])
def test_activate_is_not_answered(passive: Driver, monkeypatch: pytest.MonkeyPatch, action: str) -> None:
    silence = Silence(passive, monkeypatch)
    passive.call('activate')
    passive.call('activate')
    assert len(silence.requests) == 1

    silence.wait(ACTIVITY_TIMEOUT_MS)
    passive.call(action)

    assert len(silence.requests) == 2
    wait_until(lambda: [type(error) for error in silence.errors] == [YnisonTimeoutError])


@pytest.mark.parametrize('protocol', ['v2'], indirect=True)
def test_start_is_not_answered(passive: Driver, monkeypatch: pytest.MonkeyPatch) -> None:
    silence = Silence(passive, monkeypatch)
    passive.call('play_queue', OLD_QUEUE)
    silence.wait(TAKEOVER_TIMEOUT_MS - 1000)
    passive.call('play')
    assert len(silence.requests) == 1

    silence.wait(1000)
    passive.call('play_queue', NEW_QUEUE)

    assert len(silence.requests) == 2
    wait_until(lambda: [type(error) for error in silence.errors] == [YnisonConflictError])


@pytest.mark.parametrize('protocol', ['v2'], indirect=True)
@pytest.mark.parametrize(
    ('action', 'timeout_ms', 'error'),
    [('play_queue', TAKEOVER_TIMEOUT_MS, YnisonConflictError), ('activate', ACTIVITY_TIMEOUT_MS, YnisonTimeoutError)],
)
def test_failed_command_keeps_error(
    passive: Driver,
    handler: RecordingHandler,
    monkeypatch: pytest.MonkeyPatch,
    action: str,
    timeout_ms: int,
    error: Type[YnisonError],
) -> None:
    silence = Silence(passive, monkeypatch)
    passive.call(action, *([OLD_QUEUE] if action == 'play_queue' else []))
    silence.wait(timeout_ms)
    with pytest.raises(YnisonNoActiveDeviceError):
        passive.call('play')

    wait_until(lambda: [type(item) for item in silence.errors] == [error])
    assert handler.calls == []


@pytest.mark.parametrize('protocol', ['v2'], indirect=True)
def test_failed_command_keeps_order(
    passive: Driver, handler: RecordingHandler, monkeypatch: pytest.MonkeyPatch
) -> None:
    silence = Silence(passive, monkeypatch)
    passive.call('play_queue', OLD_QUEUE)
    goal = passive.client._session._goal
    assert goal is not None
    goal.has_seen_device = True
    goal.seen_device_id = CLIENT_DEVICE_ID
    silence.wait(TAKEOVER_TIMEOUT_MS)
    with pytest.raises(YnisonQueueBoundaryError):
        passive.call('next_track')
    wait_until(lambda: [call[:2] for call in handler.calls] == [('load', 'old')])
    passive.call('play_queue', NEW_QUEUE)
    wait_until(lambda: [call[:2] for call in handler.calls[-1:]] == [('load', 'new')])

    monkeypatch.undo()
    passive.call('pause')
    wait_until(lambda: handler.calls[-1:] == [('pause',)])

    assert [call[1] for call in handler.calls if call[0] == 'load'] == ['old', 'new']


class SilentHarness(Harness):
    """Плеер без сети, до которого не доходят ответы на запросы активности."""

    @property
    def activity_count(self) -> int:
        return self.commands.count('ActiveDeviceCommand')

    def execute(self, command: Command) -> None:
        self.run(self.session.execute(command))

    def wait(self, delta_ms: int, has_frame: bool) -> None:
        self.responses.clear()
        self.now_ms += delta_ms
        if has_frame:
            update = v2.DeviceStatesUpdate(devices=self.shared.state.devices)
            self.receive(v2.PutYnisonStateResponse(device_states_update=update))


class TestFrames:
    """Вторая версия: фреймы об устройствах, статусе и командах не сообщают активное устройство."""

    @pytest.fixture
    def player(self) -> SilentHarness:
        return SilentHarness()

    @pytest.fixture
    def active_player(self, player: SilentHarness) -> SilentHarness:
        player.execute(PlayQueueCommand(OLD_QUEUE))
        player.deliver()
        player.sent.clear()

        return player

    @pytest.mark.parametrize('has_frame', [True, False])
    @pytest.mark.parametrize('command', [PlayCommand(), PauseCommand()])
    def test_command_after_release(self, active_player: SilentHarness, has_frame: bool, command: Command) -> None:
        active_player.run(active_player.session.release())
        active_player.wait(ACTIVITY_TIMEOUT_MS, has_frame)
        active_player.execute(command)

        assert active_player.session.is_active
        assert active_player.session.state.status.paused is isinstance(command, PauseCommand)
        assert [type(error) for error in active_player.errors] == [YnisonTimeoutError]

    @pytest.mark.parametrize('has_frame', [True, False])
    def test_release_after_release(self, active_player: SilentHarness, has_frame: bool) -> None:
        active_player.run(active_player.session.release())
        active_player.wait(ACTIVITY_TIMEOUT_MS, has_frame)
        active_player.run(active_player.session.release())

        assert active_player.activity_count == 2

        active_player.receive(active_player.shared.make_active_device_update().evolve(rid=active_player.sent[-1].rid))
        assert not active_player.session.is_active

    def test_activate_after_activate(self, player: SilentHarness) -> None:
        player.run(player.session.activate())
        player.wait(ACTIVITY_TIMEOUT_MS, has_frame=True)

        assert [type(error) for error in player.errors] == [YnisonTimeoutError]

        player.run(player.session.activate())
        assert player.activity_count == 2

    def test_time_is_not_over(self, active_player: SilentHarness) -> None:
        active_player.run(active_player.session.release())
        active_player.wait(ACTIVITY_TIMEOUT_MS - 1, has_frame=True)
        active_player.run(active_player.session.release())

        assert active_player.activity_count == 1
        assert active_player.errors == []

    @pytest.mark.parametrize('has_frame', [True, False])
    def test_other_device_is_active(self, player: SilentHarness, has_frame: bool) -> None:
        player.execute(PlayQueueCommand(OLD_QUEUE))
        player.shared.state.active_device_id = PLAYER_DEVICE_ID
        player.receive(player.shared.make_active_device_update())
        assert player.session.state.active_device_id is None

        player.wait(TAKEOVER_TIMEOUT_MS, has_frame)
        player.execute(PauseCommand())

        assert player.session.state.active_device_id == PLAYER_DEVICE_ID
        assert not player.session.is_active
        assert player.sent[-1].player_command is not None
        assert [type(error) for error in player.errors] == [YnisonConflictError]

    @pytest.mark.parametrize('has_frame', [True, False])
    def test_own_device_is_active(self, player: SilentHarness, has_frame: bool) -> None:
        player.execute(PlayQueueCommand(OLD_QUEUE))
        player.shared.state.active_device_id = CLIENT_DEVICE_ID
        player.receive(player.shared.make_active_device_update().evolve(rid='other'))
        assert not player.session.is_active

        player.wait(TAKEOVER_TIMEOUT_MS, has_frame)
        player.execute(PauseCommand())

        assert player.session.is_active
        assert player.track_ids == ('old',)
        assert player.errors == []

    def test_order_after_failed_command(self, player: SilentHarness) -> None:
        player.execute(PlayQueueCommand(OLD_QUEUE))
        player.shared.state.active_device_id = CLIENT_DEVICE_ID
        player.receive(player.shared.make_active_device_update().evolve(rid='other'))
        player.wait(TAKEOVER_TIMEOUT_MS, has_frame=False)
        with pytest.raises(YnisonQueueBoundaryError):
            player.execute(NextTrackCommand())
        player.execute(PlayQueueCommand(NEW_QUEUE))
        player.wait(0, has_frame=True)

        assert [call[1] for call in player.handler.calls if call[0] == 'load'] == ['old', 'new']
        assert player.track_ids == ('new',)
