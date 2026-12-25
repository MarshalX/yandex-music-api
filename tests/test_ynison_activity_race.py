"""Запуск, пауза и отдача активности без ожидания ответов сервера: побеждает последний вызов."""

import abc
import asyncio
import threading
import time
from typing import Dict, Iterator, List, Optional, Tuple, Type, Union

import pytest
from typing_extensions import override

pytest.importorskip('betterproto')
pytest.importorskip('websockets')

from yandex_music.exceptions import YnisonConnectionClosedError, YnisonError, YnisonNoActiveDeviceError
from yandex_music.ynison import YnisonClientAsync, messages
from yandex_music.ynison._core.commands import PauseCommand, PlayCommand, PlayQueueCommand
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison._protocol.v1 import _DISCONNECT_PAUSE_AUTHOR
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import ConnectionState, Queue, QueueItem, Source, StartOptions

from .ynison_backends import Backend, V1Backend, V2Backend, make_protocol_player, make_shared_v1
from .ynison_drivers import Driver, FakeProvider, FakeProviderAsync
from .ynison_fake_server import CLIENT_DEVICE_ID, PLAYER_DEVICE_ID, wait_until
from .ynison_fake_server_v2 import FakeYnisonServerV2, SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler, make_rng
from .ynison_two_devices import PLAYER_ID, REMOTE_ID, Device, TwoDevices, TwoDevicesV2, get_ids

TIMEOUT = 5.0
ACTIONS = ('release', 'play', 'play', 'pause')
Sound = Optional[Tuple[str, bool]]


def get_sound(handler: RecordingHandler) -> Sound:
    """Возвращает загруженный трек и паузу или :obj:`None`, если плеер остановлен."""
    sound: Sound = None
    for call in handler.calls:
        if call[0] == 'load':
            sound = (str(call[1]), bool(call[3]))
        elif call[0] == 'stop':
            sound = None
        elif sound is not None and call[0] in ('pause', 'play'):
            sound = (sound[0], call[0] == 'pause')

    return sound


class Expected:
    """Чего ждёт пользователь после последнего вызова."""

    def __init__(self, track_id: Optional[str]) -> None:
        self.track_id = track_id
        self.paused = False

    def apply(self, action: str, track_id: str) -> None:
        if action == 'release':
            self.track_id = None
        elif action == 'pause':
            self.paused = True
        else:
            self.track_id = track_id
            self.paused = False

    @property
    def sound(self) -> Sound:
        return (self.track_id, self.paused) if self.track_id is not None else None


class SlowProvider(FakeProvider):
    """Собирает очередь, только когда разрешит тест."""

    def __init__(self) -> None:
        self.started = threading.Event()
        self.allowed = threading.Event()

    @override
    def build(self, source: Source, options: StartOptions) -> Queue:
        self.started.set()
        assert self.allowed.wait(TIMEOUT)

        return super().build(source, options)


class SlowProviderAsync(FakeProviderAsync):
    """То же для асинхронного плеера."""

    def __init__(self) -> None:
        self.started = threading.Event()
        self.allowed = threading.Event()

    @override
    async def build(self, source: Source, options: StartOptions) -> Queue:
        self.started.set()
        assert await asyncio.get_running_loop().run_in_executor(None, self.allowed.wait, TIMEOUT)

        return await super().build(source, options)


class DelayedMixin(TwoDevices, abc.ABC):
    """Запросы плеера доходят до сервера не сразу, но в порядке отправки."""

    def __init__(self, seed: int, size: int, is_shuffled: bool, loss: float = 0.2, backlog: int = 2) -> None:
        self.requests: List[Dict[str, object]] = []
        self.is_delayed = False
        super().__init__(seed, size, is_shuffled, loss, backlog)
        self.shared.client_id = PLAYER_ID
        self.is_delayed = True

    @override
    def apply(self, payload: Dict[str, object], sender: Device) -> None:
        if self.is_delayed and sender is self.player:
            self.requests.append(payload)
        else:
            super().apply(payload, sender)

    def serve(self) -> None:
        payload = self.requests.pop(0)
        self.is_delayed = False
        self.apply(payload, self.player)
        self.is_delayed = True

    def lose_player(self) -> None:
        """Обрывает связь: часть запросов сервер не получил, а сам обрыв мог не заметить."""
        for _ in range(self.rng.randint(0, len(self.requests))):
            self.serve()
        self.requests.clear()
        self.player.run(self.player.session.lose_connection())
        self.player.frames.clear()
        if self.rng.random() < 0.7:
            self.notice_loss()

    @abc.abstractmethod
    def notice_loss(self) -> None:
        """Сервер снимает активность с пропавшего плеера и ставит паузу."""

    def restore_player(self) -> None:
        for payload in self.player.session.connect():
            self.apply(payload, self.player)

    def step(self) -> None:
        """Сервер обрабатывает один запрос или устройство получает один фрейм."""
        waiting = [device for device in self.devices if len(device.frames) > 0]
        if len(self.requests) > 0 and (len(waiting) == 0 or self.rng.random() < 0.5):
            self.serve()
        elif len(waiting) > 0:
            device = self.rng.choice(waiting)
            self.now_ms += 1
            device.receive()

    def finish(self) -> None:
        for _ in range(500):
            if len(self.requests) == 0 and all(len(device.frames) == 0 for device in self.devices):
                return
            self.step()

        raise AssertionError('Обмен не закончился')


class DelayedV1(DelayedMixin, TwoDevices):
    @override
    def notice_loss(self) -> None:
        if self.shared.state.active_device_id_optional == PLAYER_ID:
            self.shared.state.active_device_id_optional = ''
            status = self.shared.state.player_state.status
            status.paused = True
            status.version = messages.new_version(_DISCONNECT_PAUSE_AUTHOR, self.now_ms)
            self.shared.state.rid = ''
            self.broadcast()
            self.player.frames.clear()

    @property
    def server(self) -> Tuple[Optional[str], List[str], int, bool]:
        state = self.shared.state
        active_id = state.active_device_id_optional
        ids = [item.playable_id for item in state.player_state.player_queue.playable_list]

        index = state.player_state.player_queue.current_playable_index

        return active_id if active_id != '' else None, ids, index, state.player_state.status.paused

    def take(self) -> None:
        self.shared.state.active_device_id_optional = REMOTE_ID
        self.broadcast()


class DelayedV2(DelayedMixin, TwoDevicesV2):
    """Состояние из `connect_command` сервер показывает и пульту. Это предположение."""

    @override
    def notice_loss(self) -> None:
        if self.shared_v2.disconnect(PLAYER_ID, self.now_ms):
            self.send(self.remote, self.shared_v2.make_active_device_update())

    @override
    def serve(self) -> None:
        is_connect = 'connect_command' in self.requests[0]
        super().serve()
        if is_connect:
            self.send(self.remote, v2.PutYnisonStateResponse(full_state=self.shared_v2.state))

    @property
    def server(self) -> Tuple[Optional[str], List[str], int, bool]:
        shared = self.shared_v2
        index = shared.queue.current_playable_index

        return shared.state.active_device_id, shared.track_ids, index, shared.status.paused

    def take(self) -> None:
        self.shared_v2.state.active_device_id = REMOTE_ID
        for device in self.devices:
            self.send(device, self.shared_v2.make_active_device_update())


Network = Union[DelayedV1, DelayedV2]


def make_network(kind: Type[Network], seed: int, is_active: bool) -> Tuple[Network, RecordingHandler, Expected]:
    network = kind(seed, 2, False, loss=0)
    if not is_active:
        network.player.run(network.player.session.release())
        network.finish()

    handler = network.player.session._handler
    assert isinstance(handler, RecordingHandler)
    current = network.player.queue.current_item
    assert current is not None

    return network, handler, Expected(current.id if is_active else None)


def perform(network: Network, action: str, track_id: str) -> None:
    session = network.player.session
    if action == 'release':
        network.player.run(session.release())
    elif action == 'pause':
        try:
            network.player.execute(PauseCommand())
        except YnisonNoActiveDeviceError:
            return
    else:
        network.player.execute(PlayQueueCommand(Queue.from_items((QueueItem(id=track_id),))))


def check_outcome(network: Network, handler: RecordingHandler, expected: Expected, log: List[str]) -> None:
    active_id, track_ids, index, is_paused = network.server
    remote = network.remote.session.state
    player = network.player.session.state
    assert get_sound(handler) == expected.sound, log
    assert network.player.errors == [], log
    if expected.track_id is None:
        assert (active_id, is_paused) == (None, True), log
        assert not network.player.session.is_active, log
    else:
        assert (active_id, track_ids[index], is_paused) == (PLAYER_ID, expected.track_id, expected.paused), log
        assert network.player.session.is_active, log
        assert get_ids(player.queue) == get_ids(remote.queue) == track_ids, log
        assert player.status.paused == expected.paused, log
    assert remote.active_device_id == player.active_device_id == active_id, log
    assert remote.status.paused == is_paused, log


@pytest.mark.parametrize('is_active', [False, True])
@pytest.mark.parametrize('kind', [DelayedV1, DelayedV2], ids=['v1', 'v2'])
@pytest.mark.parametrize('seed', range(150))
def test_last_call_wins(kind: Type[Network], seed: int, is_active: bool) -> None:
    network, handler, expected = make_network(kind, seed, is_active)
    log: List[str] = []
    for index in range(network.rng.randint(2, 7)):
        action = network.rng.choice(ACTIONS)
        log.append(action)
        network.now_ms += 1
        perform(network, action, f'q{index}')
        expected.apply(action, f'q{index}')
        for _ in range(network.rng.randint(0, 3)):
            log.append('<')
            network.step()
    network.finish()

    check_outcome(network, handler, expected, log)


def is_accepted(network: Network, action: str) -> bool:
    """Выполнит ли плеер вызов: без связи он бросает исключение и ничего не меняет."""
    session = network.player.session
    if session.is_ready:
        return True

    return not session.is_active if action == 'release' else session.is_active


@pytest.mark.parametrize('kind', [DelayedV1, DelayedV2], ids=['v1', 'v2'])
@pytest.mark.parametrize('seed', range(300))
def test_last_call_wins_after_connection_loss(kind: Type[Network], seed: int) -> None:
    network, handler, expected = make_network(kind, seed, is_active=seed % 2 == 0)
    is_connected = True
    log: List[str] = []
    for index in range(network.rng.randint(3, 9)):
        action = network.rng.choice((*ACTIONS, 'link', 'link'))
        log.append(action)
        network.now_ms += 1
        if action == 'link':
            if is_connected:
                network.lose_player()
            else:
                network.restore_player()
            is_connected = not is_connected
        elif is_accepted(network, action):
            perform(network, action, f'q{index}')
            expected.apply(action, f'q{index}')
        else:
            log[-1] += '!'
        for _ in range(network.rng.randint(0, 3)):
            log.append('<')
            network.step()
    if not is_connected:
        network.restore_player()
    network.finish()

    check_outcome(network, handler, expected, log)


@pytest.mark.parametrize('kind', [DelayedV1, DelayedV2], ids=['v1', 'v2'])
@pytest.mark.parametrize('seed', range(60))
def test_other_device_takes_activity(kind: Type[Network], seed: int) -> None:
    network, handler, _expected = make_network(kind, seed, is_active=seed % 2 == 0)
    log: List[str] = []
    for index in range(network.rng.randint(1, 5)):
        action = network.rng.choice(ACTIONS)
        log.append(action)
        perform(network, action, f'q{index}')
        for _ in range(network.rng.randint(0, 3)):
            network.step()
    while len(network.requests) > 0:
        network.serve()
    network.take()
    network.finish()

    assert network.server[0] == REMOTE_ID, log
    assert not network.player.session.is_active, log
    assert network.player.session.state.active_device_id == REMOTE_ID, log
    assert get_sound(handler) is None, log


@pytest.mark.parametrize('kind', [DelayedV1, DelayedV2], ids=['v1', 'v2'])
def test_resume_after_release(kind: Type[Network]) -> None:
    network, handler, _expected = make_network(kind, 1, is_active=True)
    perform(network, 'release', '')
    network.player.execute(PlayCommand())
    network.finish()

    active_id, _track_ids, _index, is_paused = network.server
    assert (active_id, is_paused) == (None, True)
    assert get_sound(handler) is None


@pytest.fixture(params=['v1', 'v2'])
def protocol(request: pytest.FixtureRequest) -> ProtocolName:
    return 'v1' if request.param == 'v1' else 'v2'


class TestPlayers:
    @pytest.fixture
    def shared_v2(self) -> SharedStateV2:
        return SharedStateV2(make_v2_state())

    @pytest.fixture
    def handler(self) -> RecordingHandler:
        return RecordingHandler()

    @pytest.fixture
    def server(self, shared_v2: SharedStateV2) -> Iterator[FakeYnisonServerV2]:
        fake = FakeYnisonServerV2(shared_v2.script)
        yield fake
        fake.close()

    @pytest.fixture
    def backend(self, protocol: ProtocolName, server: FakeYnisonServerV2, shared_v2: SharedStateV2) -> Backend:
        if protocol == 'v2':
            return V2Backend(server, shared_v2)

        shared = make_shared_v1()
        server.default_state_script = shared.script

        return V1Backend(server, shared)

    @pytest.fixture(params=['sync', 'async'])
    def player(
        self,
        request: pytest.FixtureRequest,
        protocol: ProtocolName,
        server: FakeYnisonServerV2,
        backend: Backend,
        handler: RecordingHandler,
    ) -> Iterator[Driver]:
        driver = make_protocol_player(str(request.param), server, handler, protocol)
        driver.start()
        wait_until(lambda: driver.client.connection_state is ConnectionState.PASSIVE)
        backend.set_active(None)
        wait_until(lambda: driver.client.playback_state.active_device_id is None)
        yield driver
        driver.close()

    @pytest.mark.parametrize('seed', range(12))
    def test_last_call_wins(self, player: Driver, backend: Backend, handler: RecordingHandler, seed: int) -> None:
        errors: List[YnisonError] = []
        _ = player.client.on_error(errors.append)
        rng = make_rng(seed)
        expected = Expected(None)
        log: List[str] = []
        actions = [rng.choice((*ACTIONS, 'start')) for _ in range(rng.randint(2, 6))]
        for index, action in enumerate(['play', *actions]):
            log.append(action)
            if action == 'pause' and expected.track_id is None:
                continue
            if action == 'play':
                player.call('play_queue', Queue.from_items((QueueItem(id=f'q{index}'),)))
            elif action == 'start':
                player.call('start', Source.album(f'q{index}'))
            else:
                player.call(action)
            expected.apply(action, f'q{index}-0' if action == 'start' else f'q{index}')
            time.sleep(rng.choice((0, 0, 0.002, 0.01)))

        active_id = CLIENT_DEVICE_ID if expected.track_id is not None else None
        is_paused = expected.paused or expected.track_id is None
        time.sleep(0.05)
        wait_until(lambda: get_sound(handler) == expected.sound)
        wait_until(lambda: backend.active_device_id == active_id)
        wait_until(lambda: backend.track_ids[:1] == [expected.track_id] or expected.track_id is None)
        if expected.track_id is not None or not isinstance(backend, V2Backend):
            wait_until(lambda: backend.paused == is_paused)
        wait_until(lambda: player.client.playback_state.active_device_id == active_id)

        assert errors == [], log

    def test_other_device_takes_activity(self, player: Driver, backend: Backend, handler: RecordingHandler) -> None:
        player.call('play_queue', Queue.from_items((QueueItem(id='a'),)))
        player.call('release')
        player.call('play_queue', Queue.from_items((QueueItem(id='b'),)))
        wait_until(lambda: player.client.connection_state is ConnectionState.ACTIVE)
        wait_until(lambda: backend.track_ids == ['b'] and get_sound(handler) == ('b', False))
        time.sleep(0.05)
        backend.set_active(PLAYER_DEVICE_ID)

        wait_until(lambda: player.client.playback_state.active_device_id == PLAYER_DEVICE_ID)
        wait_until(lambda: get_sound(handler) is None)
        assert player.client.connection_state is ConnectionState.PASSIVE

    def test_release_right_after_activate(self, player: Driver, backend: Backend, handler: RecordingHandler) -> None:
        errors: List[YnisonError] = []
        _ = player.client.on_error(errors.append)
        player.call('activate')
        player.call('release')
        time.sleep(0.1)

        wait_until(lambda: backend.active_device_id is None)
        wait_until(lambda: player.client.connection_state is ConnectionState.PASSIVE)
        assert get_sound(handler) is None
        assert errors == []

    def test_connection_is_lost_after_call(
        self, player: Driver, server: FakeYnisonServerV2, backend: Backend, handler: RecordingHandler
    ) -> None:
        for name in ('a', 'b'):
            player.call('play_queue', Queue.from_items((QueueItem(id=name),)))
            player.call('release')
        player.call('play_queue', Queue.from_items((QueueItem(id='c'),)))
        server._state_connections[-1].close()

        wait_until(lambda: get_sound(handler) == ('c', False))
        wait_until(lambda: backend.active_device_id == CLIENT_DEVICE_ID and backend.track_ids == ['c'])
        wait_until(lambda: not backend.paused and player.client.connection_state is ConnectionState.ACTIVE)

    def test_failed_command_is_not_repeated(
        self, player: Driver, server: FakeYnisonServerV2, backend: Backend, handler: RecordingHandler
    ) -> None:

        def send(_message: str) -> None:
            raise YnisonConnectionClosedError('fake')

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(player.client, '_dump_payload', send)
            with pytest.raises(YnisonConnectionClosedError):
                player.call('play_queue', Queue.from_items((QueueItem(id='a'),)))
        connection_count = len(server._state_connections)
        server._state_connections[-1].close()
        wait_until(lambda: len(server._state_connections) > connection_count)
        wait_until(lambda: player.client.connection_state is ConnectionState.PASSIVE)
        time.sleep(0.05)

        assert 'a' not in backend.track_ids
        assert backend.active_device_id is None
        assert get_sound(handler) is None

    @pytest.mark.parametrize('is_restarted', [False, True])
    def test_release_while_queue_is_built(
        self, player: Driver, backend: Backend, handler: RecordingHandler, is_restarted: bool
    ) -> None:
        provider: Union[SlowProvider, SlowProviderAsync]
        if isinstance(player.client, YnisonClientAsync):
            provider = player.client._queue_provider = SlowProviderAsync()
        else:
            provider = player.client._queue_provider = SlowProvider()
        errors: List[Exception] = []
        _ = player.client.on_error(errors.append)

        def start() -> None:
            try:
                player.call('start', Source.album('a'))
            except YnisonError as e:
                errors.append(e)

        thread = threading.Thread(target=start, daemon=True)
        thread.start()
        assert provider.started.wait(TIMEOUT)
        player.call('release')
        if is_restarted:
            player.call('play_queue', Queue.from_items((QueueItem(id='b'),)))
        provider.allowed.set()
        thread.join(TIMEOUT)

        assert not thread.is_alive()
        active_id = CLIENT_DEVICE_ID if is_restarted else None
        wait_until(lambda: backend.active_device_id == active_id)
        wait_until(lambda: get_sound(handler) == (('b', False) if is_restarted else None))
        time.sleep(0.05)
        assert get_sound(handler) == (('b', False) if is_restarted else None)
        assert errors == []
