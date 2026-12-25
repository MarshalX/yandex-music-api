"""Пульт и плеер на этой библиотеке: общий сервер первой версии протокола, задержки и пропуски фреймов."""

from collections import Counter
from typing import TYPE_CHECKING, Dict, List, Set

from typing_extensions import override

from yandex_music.exceptions import YnisonError
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    MoveItemCommand,
    NextTrackCommand,
    PlayIndexCommand,
    PlayQueueCommand,
    PreviousTrackCommand,
    RemoveItemsCommand,
    SetShuffleCommand,
)
from yandex_music.ynison._core.events import SessionEvents
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.session import PlayerSession
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison._protocol.v2 import V2Adapter
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import DeviceProfile, Queue, QueueItem, Source

from .ynison_fake_server import SharedState, make_state
from .ynison_fake_server_v2 import SharedStateV2, make_v2_state
from .ynison_session_harness import RecordingHandler, make_rng

if TYPE_CHECKING:
    from yandex_music.ynison._protocol.base import ProtocolAdapter
    from yandex_music.ynison._protocol.server_update import ServerUpdate

PLAYER_ID = 'fakeplayer01'
REMOTE_ID = 'fakeremote01'
MAX_ROUNDS = 200


def get_ids(queue: Queue) -> List[str]:
    return [item.id for item in queue.items]


class Device:
    """Сессия одного устройства и фреймы, которые до неё ещё не дошли."""

    def __init__(self, device_id: str, network: 'TwoDevices') -> None:
        self.device_id = device_id
        self.network = network
        self.adapter: ProtocolAdapter = network.make_adapter()
        self.errors: List[YnisonError] = []
        self.frames: List[ServerUpdate] = []
        self.sent_count = 0
        events = SessionEvents()
        events.error.listeners.append(self.errors.append)
        is_player = device_id == PLAYER_ID
        self.session = PlayerSession(
            self.adapter,
            device_id,
            DeviceProfile(device_id, can_be_player=is_player, volume=0.5),
            events,
            handler=RecordingHandler() if is_player else None,
            clock=lambda: network.now_ms,
            rng=make_rng(network.rng.randrange(1000)),
        )
        self.run(self.session.start())
        for payload in self.session.connect():
            network.apply(payload, self)

    @property
    def queue(self) -> Queue:
        return self.session.state.queue

    def run(self, output: SessionOutput) -> None:
        for call in output.calls:
            _ = call.invoke()
            self.session.finish_call(call)
        for payload in output.payloads:
            self.network.apply(payload, self)

    def execute(self, command: Command) -> None:
        self.run(self.session.execute(command))

    def receive(self) -> None:
        self.run(self.session.receive(self.frames.pop(0)))


class TwoDevices:
    """Сервер хранит последнее присланное состояние и рассылает его обоим устройствам."""

    def __init__(self, seed: int, size: int, is_shuffled: bool, loss: float = 0.2, backlog: int = 2) -> None:
        self.rng = make_rng(seed)
        self.adapter = V1Adapter()
        self.loss = loss
        self.backlog = backlog
        self.now_ms = 1_000_000
        self.added: Set[str] = set()
        self.removed: Set[str] = set()
        self.originals: Set[str] = set()
        self.problems: List[str] = []
        self.shared = SharedState(make_state(active=False))
        self.shared.state.devices.clear()
        state = make_v2_state()
        state.devices = []
        state.active_device_id = None
        self.shared_v2 = SharedStateV2(state)
        self.devices: List[Device] = []
        self.player = Device(PLAYER_ID, self)
        self.devices.append(self.player)
        self.remote = Device(REMOTE_ID, self)
        self.devices.append(self.remote)
        self.broadcast()
        self.deliver_all()

        self.player.run(self.player.session.activate())
        self.deliver_all()
        items = tuple(QueueItem(id=f't{index}') for index in range(size))
        queue = Queue.from_items(items, source=Source.playlist('fake:1'), current_index=self.rng.randrange(size))
        if is_shuffled:
            queue = queue_ops.set_shuffle(queue, enabled=True, rng=self.rng)
        self.player.execute(PlayQueueCommand(queue))
        self.deliver_all()
        self.originals = set(get_ids(queue))
        self.problems.clear()

    def make_adapter(self) -> 'ProtocolAdapter':
        return V1Adapter()

    def apply(self, payload: Dict[str, object], sender: Device) -> None:
        self.now_ms += 1
        sender.sent_count += 1
        self.shared.apply(ynison_state.PutYnisonStateRequest().from_dict(payload))
        self.broadcast()

    def broadcast(self) -> None:
        frame = self.adapter.decode(self.shared.state.to_dict(), self.now_ms)
        for device in self.devices:
            if len(device.frames) > 0 and self.rng.random() < self.loss:
                _ = device.frames.pop()
            device.frames.append(frame)

    def deliver_all(self) -> None:
        for _ in range(MAX_ROUNDS):
            waiting = [device for device in self.devices if len(device.frames) > 0]
            if len(waiting) == 0:
                return
            for device in waiting:
                self.receive(device)

        self.problems.append('endless: устройства отвечают друг другу без конца')

    def receive(self, device: Device) -> None:
        self.now_ms += 1
        device.receive()
        self.check_originals()

    def check_originals(self) -> None:
        """Проверяет, что исходные треки не пропали без удаления и ничего не повторилось."""
        counts = Counter(get_ids(self.player.queue))
        lost = sorted(self.originals - counts.keys() - self.removed)
        repeated = sorted(item for item, count in counts.items() if count > 1)
        if len(lost) > 0:
            self.problems.append(f'lost: {lost[:5]} of {len(lost)}')
        if len(repeated) > 0:
            self.problems.append(f'repeated: {repeated[:5]} of {len(repeated)}')

    def check_all(self) -> None:
        """Проверяет, что без одновременных правок применена каждая: добавления, удаления и текущий трек."""
        ids = set(get_ids(self.player.queue))
        expected = (self.originals | self.added) - self.removed
        if ids != expected:
            self.problems.append(f'content: lost {sorted(expected - ids)[:5]}, grown {sorted(ids - expected)[:5]}')

        current = self.player.queue.current_item
        remote_current = self.remote.queue.current_item
        if current is None or remote_current is None or current.id != remote_current.id:
            self.problems.append('current: устройства показывают разные треки')

    def edit(self, device: Device, step: int) -> str:
        """Выполняет случайную команду."""
        queue = device.queue
        size = len(queue.items)
        name = self.rng.choice(['add', 'add', 'next', 'previous', 'play', 'remove', 'move', 'shuffle'])
        command: Command = NextTrackCommand()

        if name == 'add':
            items = tuple(QueueItem(id=f'{device.device_id[4]}{step}-{n}') for n in range(self.rng.randint(1, 3)))
            self.added.update(item.id for item in items)
            command = AddTracksCommand(items, at=self.rng.choice([None, queue.current_index + 1]))
        elif name == 'previous':
            command = PreviousTrackCommand(force=True)
        elif name == 'play':
            command = PlayIndexCommand(self.rng.randrange(size))
        elif name == 'remove':
            added = [place for place, item in enumerate(queue.items) if item.id in self.added]
            index = self.rng.choice(added) if len(added) > 0 and self.rng.random() < 0.5 else self.rng.randrange(size)
            self.removed.add(queue.items[index].id)
            command = RemoveItemsCommand((index,))
        elif name == 'move':
            command = MoveItemCommand(self.rng.randrange(size), self.rng.randrange(size))
        elif name == 'shuffle':
            command = SetShuffleCommand(enabled=queue.shuffle is None)

        self.now_ms += 1
        try:
            device.execute(command)
        except YnisonError:
            return f'{name}!'

        return name

    def run_in_turn(self, steps: int) -> List[str]:
        """Выполняет команды по одной: следующая после того, как устройства получили предыдущую."""
        log: List[str] = []
        for step in range(steps):
            device = self.rng.choice([self.player, self.remote, self.remote])
            log.append(f'{device.device_id[4]}:{self.edit(device, step)}')
            self.deliver_all()
            self.check_all()
            if len(self.problems) > 0:
                return log

        return log

    def run(self, steps: int) -> List[str]:
        """Чередует команды обоих устройств с доставкой фреймов. Возвращает журнал до первой ошибки."""
        log: List[str] = []
        for step in range(steps):
            is_late = any(len(device.frames) > self.backlog for device in self.devices)
            if not is_late and self.rng.random() < 0.5:
                device = self.rng.choice([self.player, self.remote, self.remote])
                log.append(f'{device.device_id[4]}:{self.edit(device, step)}')
            else:
                waiting = [device for device in self.devices if len(device.frames) > 0]
                if len(waiting) > 0:
                    device = self.rng.choice(waiting)
                    log.append(f'{device.device_id[4]}<')
                    self.receive(device)
            if len(self.problems) > 0:
                return log

        self.deliver_all()

        return log


class TwoDevicesV2(TwoDevices):
    """То же для второй версии: пульт шлёт команды, плеер отчёты, а теряться могут только отчёты."""

    @override
    def make_adapter(self) -> 'ProtocolAdapter':
        return V2Adapter()

    @override
    def broadcast(self) -> None:
        for device in self.devices:
            self.send(device, v2.PutYnisonStateResponse(full_state=self.shared_v2.state))

    def send(self, device: Device, response: v2.PutYnisonStateResponse) -> None:
        device.frames.append(device.adapter.decode(dict(response.to_dict()), self.now_ms))

    @override
    def apply(self, payload: Dict[str, object], sender: Device) -> None:
        self.now_ms += 1
        sender.sent_count += 1
        request = v2.PutYnisonStateRequest.from_dict(payload)
        is_report = request.player_state_command is not None
        self.shared_v2.client_id = sender.device_id
        if request.player_command is not None:
            self.shared_v2.client_id = PLAYER_ID

        for response in self.shared_v2.apply(request):
            is_forwarded = response.forwarded_player_command is not None
            self.send(self.player if is_forwarded else sender, response)
            if response.active_device_update is not None and not is_report:
                self.send(self.remote if sender is self.player else self.player, response)
        if is_report and sender is self.player and len(self.devices) > 1 and self.rng.random() >= self.loss:
            self.send(self.remote, self.shared_v2.make_state_update())

    def disconnect_player(self, has_new_revision: bool = False) -> None:
        """Обрывает связь с плеером. Пульту сервер присылает состояние без активного устройства."""
        self.player.run(self.player.session.lose_connection())
        self.player.frames.clear()
        if self.shared_v2.disconnect(PLAYER_ID, self.now_ms):
            if has_new_revision:
                self.shared_v2._touch()
            self.send(self.remote, self.shared_v2.make_active_device_update())

    def connect_player(self) -> None:
        for payload in self.player.session.connect():
            self.apply(payload, self.player)
