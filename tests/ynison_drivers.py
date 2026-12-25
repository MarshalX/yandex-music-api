"""Единый интерфейс к синхронному и асинхронному плееру, чтобы проверять их одними сценариями."""

import abc
import asyncio
import threading
from typing import TYPE_CHECKING, Callable, Coroutine, List, Optional, Sequence, Union

from typing_extensions import override

from yandex_music.exceptions import YnisonError
from yandex_music.ynison import YnisonClient, YnisonClientAsync, YnisonPlayer, YnisonPlayerAsync
from yandex_music.ynison.playback import (
    DeviceProfile,
    PlayerHandler,
    Queue,
    QueueItem,
    QueueProvider,
    QueueProviderAsync,
    Source,
    StartOptions,
)

from .ynison_fake_server import CLIENT_DEVICE_ID, FakeYnisonServer

if TYPE_CHECKING:
    from concurrent.futures import Future

TIMEOUT = 5.0


def make_wave_items(queue: Queue) -> Sequence[QueueItem]:
    if queue.wave is not None and queue.wave.session_id == 'broken':
        raise ValueError('fake')

    return (QueueItem(id=f'wave-{len(queue.items)}'),)


def make_source_queue(source: Source, options: StartOptions) -> Queue:
    if source.id == 'broken':
        raise ValueError('fake')

    return Queue.from_items(
        (QueueItem(id=f'{source.id}-0'), QueueItem(id=f'{source.id}-1')),
        source=source,
        current_index=options.index if options.index is not None else 0,
    )


class FakeProvider(QueueProvider):
    @override
    def build(self, source: Source, options: StartOptions) -> Queue:
        return make_source_queue(source, options)

    @override
    def extend(self, queue: Queue) -> Sequence[QueueItem]:
        return make_wave_items(queue)


class FakeProviderAsync(QueueProviderAsync):
    @override
    async def build(self, source: Source, options: StartOptions) -> Queue:
        await asyncio.sleep(0)
        return make_source_queue(source, options)

    @override
    async def extend(self, queue: Queue) -> Sequence[QueueItem]:
        await asyncio.sleep(0)
        return make_wave_items(queue)


class Driver(abc.ABC):
    """Запускает `connect()` в фоне и вызывает методы клиента, дожидаясь результата."""

    client: Union[YnisonClient, YnisonClientAsync]

    @abc.abstractmethod
    def start(self) -> None:
        """Запускает подключение."""

    @abc.abstractmethod
    def call(self, name: str, *args: object) -> None:
        """Вызывает метод клиента."""

    @abc.abstractmethod
    def join(self) -> Optional[BaseException]:
        """Ждёт завершения `connect()` и возвращает его исключение."""

    @abc.abstractmethod
    def close(self) -> None:
        """Отключает клиента."""


class SyncDriver(Driver):
    def __init__(self, client: YnisonClient) -> None:
        self.client = client
        self._player = client
        self._failures: List[BaseException] = []
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        try:
            self._player.connect()
        except YnisonError as e:
            self._failures.append(e)

    @override
    def start(self) -> None:
        self._thread.start()

    @override
    def call(self, name: str, *args: object) -> None:
        getattr(self.client, name)(*args)

    @override
    def join(self) -> Optional[BaseException]:
        self._thread.join(TIMEOUT)
        assert not self._thread.is_alive()
        return self._failures[0] if len(self._failures) > 0 else None

    @override
    def close(self) -> None:
        self._player.disconnect()
        self._thread.join(TIMEOUT)


class AsyncDriver(Driver):
    def __init__(self, client: YnisonClientAsync) -> None:
        self.client = client
        self._player = client
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever, daemon=True)
        self._thread.start()
        self._connect: Optional[Future[None]] = None

    @override
    def start(self) -> None:
        self._connect = asyncio.run_coroutine_threadsafe(self._player.connect(), self._loop)

    @override
    def call(self, name: str, *args: object) -> None:
        method: Callable[..., Coroutine[object, object, None]] = getattr(self._player, name)
        asyncio.run_coroutine_threadsafe(method(*args), self._loop).result(TIMEOUT)

    @override
    def join(self) -> Optional[BaseException]:
        assert self._connect is not None
        return self._connect.exception(TIMEOUT)

    @override
    def close(self) -> None:
        self.call('disconnect')
        _ = self.join()
        _ = self._loop.call_soon_threadsafe(self._loop.stop)
        self._thread.join(TIMEOUT)
        self._loop.close()


def make_player_driver(kind: str, server: FakeYnisonServer, handler: PlayerHandler) -> Driver:
    profile = DeviceProfile('Test Player', app_name='fake-app', app_version='1.2', volume=0.5)

    if kind == 'sync':
        player = YnisonPlayer('fake-token', handler, profile, device_id=CLIENT_DEVICE_ID, queue_provider=FakeProvider())
        _ = server.patch_client(player)
        return SyncDriver(player)

    player_async = YnisonPlayerAsync(
        'fake-token', handler, profile, device_id=CLIENT_DEVICE_ID, queue_provider=FakeProviderAsync()
    )
    _ = server.patch_client(player_async)
    return AsyncDriver(player_async)


def make_remote_driver(kind: str, server: FakeYnisonServer) -> Driver:
    if kind == 'sync':
        client = YnisonClient('fake-token', device_id=CLIENT_DEVICE_ID)
        return SyncDriver(server.patch_client(client))

    client_async = YnisonClientAsync('fake-token', device_id=CLIENT_DEVICE_ID)
    return AsyncDriver(server.patch_client(client_async))
