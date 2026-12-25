"""Единый взгляд на состояние фейкового сервера, чтобы проверять обе версии протокола одними сценариями."""

import abc
from typing import List, Optional

from typing_extensions import override

from yandex_music.ynison import YnisonClient, YnisonClientAsync, YnisonPlayer, YnisonPlayerAsync
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.models import v2, ynison_state
from yandex_music.ynison.playback import ConnectionType, DeviceProfile, PlayerHandler

from .ynison_drivers import AsyncDriver, Driver, FakeProvider, FakeProviderAsync, SyncDriver
from .ynison_fake_server import (
    CLIENT_DEVICE_ID,
    PLAYER_DEVICE_ID,
    FakeYnisonServer,
    SharedState,
    make_playing_status,
    make_state,
)
from .ynison_fake_server_v2 import FakeYnisonServerV2, SharedStateV2, make_v2_state
from .ynison_session_harness import foreign_version


class Backend(abc.ABC):
    """Состояние на сервере и действия другого устройства."""

    @property
    @abc.abstractmethod
    def track_ids(self) -> List[str]:
        """Идентификаторы треков очереди."""

    @property
    @abc.abstractmethod
    def index(self) -> int:
        """Индекс текущего трека."""

    @property
    @abc.abstractmethod
    def paused(self) -> bool:
        """Стоит ли воспроизведение на паузе."""

    @property
    @abc.abstractmethod
    def position_ms(self) -> int:
        """Позиция из последнего отчёта."""

    @property
    @abc.abstractmethod
    def speed(self) -> float:
        """Скорость."""

    @property
    @abc.abstractmethod
    def repeats_all(self) -> bool:
        """Включён ли повтор всей очереди."""

    @property
    @abc.abstractmethod
    def order(self) -> List[int]:
        """Порядок перемешивания."""

    @property
    @abc.abstractmethod
    def active_device_id(self) -> Optional[str]:
        """Активное устройство."""

    @abc.abstractmethod
    def get_volume(self, device_id: str) -> float:
        """Возвращает громкость устройства."""

    @abc.abstractmethod
    def set_active(self, device_id: Optional[str], notify: bool = True) -> None:
        """Меняет активное устройство."""

    @abc.abstractmethod
    def press_next(self) -> None:
        """Другое устройство просит активное включить следующий трек."""

    @abc.abstractmethod
    def set_client_volume(self, volume: float) -> None:
        """Другое устройство меняет громкость тестируемого."""


class V1Backend(Backend):
    def __init__(self, server: FakeYnisonServer, shared: SharedState) -> None:
        self._server = server
        self._shared = shared
        self._version = 100

    @property
    @override
    def track_ids(self) -> List[str]:
        return [item.playable_id for item in self._queue.playable_list]

    @property
    @override
    def index(self) -> int:
        return self._queue.current_playable_index

    @property
    @override
    def paused(self) -> bool:
        return self._shared.state.player_state.status.paused

    @property
    @override
    def position_ms(self) -> int:
        return self._shared.state.player_state.status.progress_ms

    @property
    @override
    def speed(self) -> float:
        return self._shared.state.player_state.status.playback_speed

    @property
    @override
    def repeats_all(self) -> bool:
        return self._queue.options.repeat_mode == ynison_state.PlayerStateOptionsRepeatMode.ALL

    @property
    @override
    def order(self) -> List[int]:
        return self._queue.shuffle_optional.playable_indices

    @property
    @override
    def active_device_id(self) -> Optional[str]:
        device_id = self._shared.state.active_device_id_optional
        return device_id if device_id != '' else None

    @override
    def get_volume(self, device_id: str) -> float:
        return self._shared.get_device(device_id).volume_info.volume

    @override
    def set_active(self, device_id: Optional[str], notify: bool = True) -> None:
        self._shared.state.active_device_id_optional = device_id
        if notify:
            self._shared.push(self._server)

    @override
    def press_next(self) -> None:
        with self._shared.edit(self._server) as state:
            state.player_state.player_queue.current_playable_index += 1
            state.player_state.player_queue.version = self._next_version()
            state.player_state.status = make_playing_status(progress_ms=0, paused=False)
            state.player_state.status.version = self._next_version()

    @override
    def set_client_volume(self, volume: float) -> None:
        with self._shared.edit(self._server):
            self._shared.get_device(CLIENT_DEVICE_ID).volume_info = ynison_state.DeviceVolume(
                volume=volume, version=self._next_version()
            )

    @property
    def _queue(self) -> ynison_state.PlayerQueue:
        return self._shared.state.player_state.player_queue

    def _next_version(self) -> ynison_state.UpdateVersion:
        self._version += 1
        return foreign_version(self._version)


class V2Backend(Backend):
    def __init__(self, server: FakeYnisonServerV2, shared: SharedStateV2) -> None:
        self._server = server
        self._shared = shared

    @property
    @override
    def track_ids(self) -> List[str]:
        return self._shared.track_ids

    @property
    @override
    def index(self) -> int:
        return self._shared.queue.current_playable_index

    @property
    @override
    def paused(self) -> bool:
        return self._shared.status.paused

    @property
    @override
    def position_ms(self) -> int:
        return self._shared.status.progress_ms

    @property
    @override
    def speed(self) -> float:
        return self._shared.status.playback_speed

    @property
    @override
    def repeats_all(self) -> bool:
        return self._shared.options.repeat_mode is v2.RepeatMode.REPEAT_MODE_ALL

    @property
    @override
    def order(self) -> List[int]:
        shuffle = self._shared.options.shuffle
        return shuffle.playable_indices if shuffle is not None else []

    @property
    @override
    def active_device_id(self) -> Optional[str]:
        return self._shared.state.active_device_id

    @override
    def get_volume(self, device_id: str) -> float:
        volume_info = self._shared.get_device(device_id).volume_info
        assert volume_info is not None
        return volume_info.volume

    @override
    def set_active(self, device_id: Optional[str], notify: bool = True) -> None:
        self._shared.state.active_device_id = device_id
        if notify:
            self._shared.push(self._server, self._shared.make_active_device_update())

    @override
    def press_next(self) -> None:
        self._shared.forward(self._server, v2.PlayerCommand(next=v2.NextCommand()))

    @override
    def set_client_volume(self, volume: float) -> None:
        device = self._shared.get_device(CLIENT_DEVICE_ID)
        device.volume_info = v2.DeviceVolume(volume=volume)
        update = v2.DeviceStatesUpdate(devices=[device])
        self._shared.push(self._server, v2.PutYnisonStateResponse(device_states_update=update))


def make_shared_v1() -> SharedState:
    shared = SharedState(make_state(status=make_playing_status(progress_ms=1000, paused=False)))
    shared.get_device(PLAYER_DEVICE_ID).capabilities.can_be_player = True
    return shared


def make_shared_v2() -> SharedStateV2:
    return SharedStateV2(make_v2_state())


def make_protocol_remote(kind: str, server: FakeYnisonServer, protocol: ProtocolName) -> Driver:
    """Создаёт пульт с заданной версией протокола."""
    if kind == 'sync':
        client = YnisonClient(
            'fake-token', device_id=CLIENT_DEVICE_ID, queue_provider=FakeProvider(), protocol=protocol
        )
        return SyncDriver(server.patch_client(client))

    client_async = YnisonClientAsync(
        'fake-token', device_id=CLIENT_DEVICE_ID, queue_provider=FakeProviderAsync(), protocol=protocol
    )
    return AsyncDriver(server.patch_client(client_async))


def make_protocol_player(
    kind: str,
    server: FakeYnisonServer,
    handler: PlayerHandler,
    protocol: ProtocolName,
    connection_type: ConnectionType = ConnectionType.STANDARD,
) -> Driver:
    """Создаёт плеер с заданной версией протокола."""
    profile = DeviceProfile('Test Player', volume=0.5, connection_type=connection_type)

    if kind == 'sync':
        player = YnisonPlayer(
            'fake-token',
            handler,
            profile,
            device_id=CLIENT_DEVICE_ID,
            queue_provider=FakeProvider(),
            protocol=protocol,
        )
        _ = server.patch_client(player)
        return SyncDriver(player)

    player_async = YnisonPlayerAsync(
        'fake-token',
        handler,
        profile,
        device_id=CLIENT_DEVICE_ID,
        queue_provider=FakeProviderAsync(),
        protocol=protocol,
    )
    _ = server.patch_client(player_async)
    return AsyncDriver(player_async)
