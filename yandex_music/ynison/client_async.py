"""Асинхронный клиент Ynison."""

import asyncio
import contextlib
import inspect
import time
from typing import AsyncGenerator, Awaitable, Callable, Coroutine, Optional, Sequence, Set, TypeVar

from typing_extensions import Self, override

from yandex_music.exceptions import (
    YnisonConflictError,
    YnisonConnectionClosedError,
    YnisonError,
    YnisonTimeoutError,
    YnisonUnsupportedError,
)
from yandex_music.utils.json_backend import JsonBackend
from yandex_music.utils.schema_mismatch import SchemaMismatchHandler
from yandex_music.ynison import _transport, messages
from yandex_music.ynison._base import _Build, _YnisonClientBase, is_connection_error, logger
from yandex_music.ynison._core.calls import Call, CallKind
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
    SetSpeedCommand,
    StartCommand,
)
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._protocol.base import Payload
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison._waiting import wait_for
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.models.ynison_redirect import RedirectResponse
from yandex_music.ynison.playback import Queue, QueueItem, QueueProviderAsync, RepeatMode, Source, StartOptions

AsyncStateListener = Callable[[ynison_state.PutYnisonStateResponse], Optional[Awaitable[None]]]

_SESSION_CLEANUP_TIMEOUT = 2.0
_CLOSE_TIMEOUT = 1.0
_DRAIN_INTERVAL = 0.01

_PayloadT = TypeVar('_PayloadT')
_ResultT = TypeVar('_ResultT')


async def _invoke_listener(listener: Callable[[_PayloadT], object], payload: _PayloadT, kind: str) -> None:
    try:
        result = listener(payload)
        if inspect.isawaitable(result):
            await result
    except Exception:  # noqa: BLE001
        logger.exception('Ynison: исключение в %s listener %r', kind, listener)


async def _abort_stalled(transport: asyncio.WriteTransport) -> None:
    deadline = time.monotonic() + _CLOSE_TIMEOUT
    while transport.get_write_buffer_size() > 0 and not transport.is_closing():
        if time.monotonic() > deadline:
            transport.abort()
            return
        await asyncio.sleep(_DRAIN_INTERVAL)


async def _close_connection(connection: _transport.AsyncConnection) -> None:
    await _abort_stalled(connection.transport)
    closing = asyncio.ensure_future(connection.close())
    try:
        _ = await asyncio.wait({closing}, timeout=_CLOSE_TIMEOUT)
    finally:
        # иначе asyncio пишет `unclosed transport`, если loop завершится раньше SSL shutdown
        connection.transport.abort()

    await closing


async def _wait_provider(task: 'asyncio.Future[_ResultT]') -> _ResultT:
    try:
        _ = await asyncio.wait({task})
    except asyncio.CancelledError:
        _ = task.cancel()
        raise

    try:
        return task.result()
    except asyncio.CancelledError as e:
        raise YnisonError('queue_provider отменил запрос') from e


def _drop_connection(opening: 'asyncio.Future[_transport.AsyncConnection]') -> None:
    if not opening.cancelled() and opening.exception() is None:
        opening.result().transport.close()


async def _finish(ending: 'asyncio.Future[None]') -> None:
    try:
        _ = await asyncio.wait({ending})
    except asyncio.CancelledError:
        await _finish(ending)
        raise

    ending.result()


class YnisonClientAsync(_YnisonClientBase[AsyncStateListener]):
    """Асинхронный клиент Ynison.

    Асинхронный аналог :class:`yandex_music.ynison.YnisonClient` с тем же
    интерфейсом: все операции ввода-вывода являются корутинами. При обрыве соединения
    клиент сам переподключается (каждый раз заново проходя редирект).

    Для разовых сценариев используйте асинхронный контекстный менеджер :meth:`session`
    или функции из :mod:`yandex_music.ynison.simple_async`.

    Note:
        Один `device_id` может использоваться только одним живым подключением:
        новое подключение с тем же идентификатором вытесняет старое, и старое
        завершается с :class:`yandex_music.exceptions.YnisonDeviceDisplacedError`.

    Note:
        Listener'ы состояния вызываются последовательно внутри receive-loop'а, чтобы
        сохранить порядок фреймов. Долгие операции в listener'е задерживают приём
        следующих фреймов, поэтому выносите их в отдельные задачи.

    Пример:
        >>> async with YnisonClientAsync(token).session() as client:
        ...     print(client.current_playable)
        ...     await client.next_track()
    """

    def __init__(
        self,
        token: str,
        device_id: Optional[str] = None,
        device_title: str = messages.DEFAULT_DEVICE_TITLE,
        max_reconnect_attempts: Optional[int] = None,
        json_backend: Optional[JsonBackend] = None,
        queue_provider: Optional[QueueProviderAsync] = None,
        protocol: ProtocolName = 'v1',
        report_unknown_fields: bool = False,
        on_schema_mismatch: Optional[SchemaMismatchHandler] = None,
    ) -> None:
        """Создаёт клиента. Подключение выполняется await'ом :meth:`connect` или через :meth:`session`.

        Клиента можно создавать вне запущенного event loop'а: asyncio-примитивы
        создаются при подключении.

        Args:
            token: OAuth-токен Yandex Music.
            device_id: Идентификатор этого клиента в Ynison-сессии. По умолчанию
                детерминированный, вычисленный из токена, чтобы повторные запуски
                не плодили новые устройства.
            device_title: Название устройства, которое увидят другие клиенты.
            max_reconnect_attempts: Сколько подряд неудачных переподключений допускается,
                прежде чем :meth:`connect` завершится ошибкой. :obj:`None` означает без ограничения.
                Счётчик сбрасывает первое состояние от сервера, даже если соединение сразу оборвалось.
                Частоту таких подключений сдерживает пауза: она растёт, пока соединение не проработает 30 секунд.
            json_backend: JSON библиотека. По умолчанию используется глобальная,
                см. :func:`yandex_music.utils.json_backend.set_default_json_backend`.
            queue_provider: Источник треков для :meth:`start`.
            protocol: Версия протокола: `v1`, `v2` или `auto`. Вторая версия экспериментальная.
                `auto` начинает с неё и переходит на первую, если этого требует сервер, в том числе
                посреди сессии.
            report_unknown_fields: Сообщать о полях от сервера, которых нет в моделях, как у
                :class:`yandex_music.Client`. Значения в отчёт не попадают.
            on_schema_mismatch: Обычная функция, не корутина, которая получает отчёт
                :class:`yandex_music.utils.schema_mismatch.SchemaMismatch` вместо записи в лог.
                Вызывается один раз на модель и набор полей за процесс.
                Работает только вместе с `report_unknown_fields=True`.

        Raises:
            :class:`ValueError`: Если версия протокола неизвестна.
        """
        super().__init__(
            token,
            device_id,
            device_title,
            max_reconnect_attempts,
            json_backend,
            has_queue_provider=queue_provider is not None,
            protocol=protocol,
            report_unknown_fields=report_unknown_fields,
            on_schema_mismatch=on_schema_mismatch,
        )
        self._queue_provider = queue_provider
        self._stop: Optional[asyncio.Event] = None
        self._connection: Optional[_transport.AsyncConnection] = None
        self._redirect_connection: Optional[_transport.AsyncConnection] = None
        self._first_state: Optional[asyncio.Event] = None
        self._background_tasks: Set[asyncio.Task[None]] = set()
        self._provider_tasks: Set[asyncio.Task[None]] = set()
        self._ready: Optional[asyncio.Event] = None
        self._session_lock: Optional[asyncio.Lock] = None
        self._dispatcher: Optional[asyncio.Task[None]] = None
        self._loading: Optional[asyncio.Future[object]] = None
        self._building: Optional[asyncio.Future[Queue]] = None
        self._loop_task: Optional[asyncio.Task[object]] = None

    @override
    def on_state(self, listener: AsyncStateListener) -> AsyncStateListener:
        """Регистрирует listener, вызываемый на каждый фрейм состояния.

        Можно использовать как декоратор. Listener может быть синхронным или асинхронным.
        Исключения listener'а логируются в логгер `yandex_music.ynison` и не прерывают приём фреймов.

        Args:
            listener: Callable, принимающий
                :class:`yandex_music.ynison.models.ynison_state.PutYnisonStateResponse`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        return super().on_state(listener)

    def _begin(self) -> asyncio.Event:
        if self._running:
            raise YnisonError('Клиент уже подключён; вызовите disconnect() перед повторным подключением')
        self._running = True
        self._stop = asyncio.Event()
        self._ready = asyncio.Event()
        self._session_lock = asyncio.Lock()
        self._reset_connection_state()
        self._forget_foreign_dispatcher()
        self._building = None
        return self._stop

    def _forget_foreign_dispatcher(self) -> None:
        dispatcher = self._dispatcher
        if dispatcher is not None and dispatcher.get_loop() is not asyncio.get_event_loop():
            self._dispatcher = None

    async def _end(self, stop: asyncio.Event) -> None:
        for task in self._provider_tasks:
            _ = task.cancel()

        async with self._get_session_lock():
            is_resumable = not stop.is_set() and self._is_resumable()
            self._running = False
            self._connection = None
            self._redirect_connection = None
            await self._apply(self._session.stop(is_resumable))

        if self._loading is not None and not is_resumable:
            _ = self._loading.cancel()
        await self._finish_calls()

        if len(self._background_tasks) > 0:
            await asyncio.gather(*self._background_tasks, return_exceptions=True)

    async def connect(self) -> None:
        """Корутина цикла подключения.

        Получает редирект, подключается к state-хосту и обрабатывает входящие фреймы.
        При потере соединения переподключается. Завершается после :meth:`disconnect`.
        Отмена задачи останавливает клиента так же, как :meth:`disconnect`.
        До первого состояния от сервера `connection_state` остаётся `CONNECTING`, сколько бы сервер ни молчал.

        Пример:
            >>> client = YnisonClientAsync(token)
            >>> task = asyncio.create_task(client.connect())

        Raises:
            :class:`yandex_music.exceptions.YnisonUnauthorizedError`: Неверный или истёкший токен.
            :class:`yandex_music.exceptions.YnisonDeviceDisplacedError`: Подключился другой клиент
                с тем же `device_id`.
            :class:`yandex_music.exceptions.YnisonProtocolError`: Сервер не поддерживает выбранную версию протокола.
            :class:`yandex_music.exceptions.YnisonError`: Клиент уже запущен, или превышен
                `max_reconnect_attempts` (выбрасывается последняя ошибка соединения).
        """
        await self._work(self._begin())

    async def disconnect(self) -> None:
        """Останавливает подключение.

        Корутина :meth:`connect` завершится в ближайшее время. Повторный вызов ничего не делает.
        После отключения клиента можно подключить заново.
        """
        if not self._running or self._stop is None:
            return
        self._stop.set()
        for connection in (self._redirect_connection, self._connection):
            if connection is not None:
                with contextlib.suppress(Exception):
                    await _close_connection(connection)

    @contextlib.asynccontextmanager
    async def session(self, timeout: float = 10.0) -> AsyncGenerator[Self, None]:
        """Асинхронный контекстный менеджер для подключения на время блока.

        Запускает :meth:`connect` как :class:`asyncio.Task`, ждёт первый фрейм
        состояния и отдаёт клиента с заполненным :attr:`latest_state`. По выходу
        из блока отключается и дожидается завершения задачи.

        Args:
            timeout: Максимальное время ожидания начального фрейма, в секундах.

        Yields:
            :obj:`yandex_music.ynison.YnisonClientAsync`: Этот же клиент, уже с загруженным состоянием.

        Raises:
            :class:`yandex_music.exceptions.YnisonTimeoutError`: Если начальный фрейм не пришёл за `timeout` секунд.
            :class:`yandex_music.exceptions.YnisonUnauthorizedError`: Неверный или истёкший токен.
            :class:`yandex_music.exceptions.YnisonError`: Любая другая терминальная ошибка подключения.
        """
        stop = self._begin()
        ready = asyncio.Event()

        self._first_state = ready
        task = asyncio.ensure_future(self._work(stop))
        waiter = asyncio.ensure_future(ready.wait())

        try:
            done, _ = await asyncio.wait({task, waiter}, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
            if len(done) == 0:
                raise YnisonTimeoutError(f'Превышено время ожидания начального состояния ({timeout}с)') from (
                    self._last_error
                )
            if task in done:
                _ = task.result()  # пробрасывает терминальную ошибку подключения
                if not self._has_state:
                    raise YnisonConnectionClosedError('Соединение закрыто до получения начального состояния')

            yield self
        finally:
            _ = waiter.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await waiter
            self._first_state = None
            await self.disconnect()
            _, pending = await asyncio.wait({task}, timeout=_SESSION_CLEANUP_TIMEOUT)
            for leftover in pending:
                _ = leftover.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await task

    async def _work(self, stop: asyncio.Event) -> None:
        try:
            await self._run(stop)
        except (asyncio.CancelledError, KeyboardInterrupt, SystemExit):
            stop.set()
            raise
        finally:
            await _finish(asyncio.ensure_future(self._end(stop)))

    async def _run(self, stop: asyncio.Event) -> None:
        self._loop_task = asyncio.current_task()
        async with self._get_session_lock():
            await self._apply(self._session.start())

        while not stop.is_set():
            self._prepare_attempt()
            try:
                await self._serve(await self._fetch_redirect(stop), stop)
                error: YnisonError = self._make_loss_error('Сервер закрыл соединение')
            except (YnisonError, OSError, asyncio.TimeoutError, _transport.WebSocketException) as e:
                if stop.is_set():
                    return
                error = self._to_reconnectable_error(e)
            if stop.is_set():
                return

            async with self._get_session_lock():
                if self._fall_back(error):
                    continue

            self._remember_error(error)
            await self._emit_error(error)
            delay = self._next_reconnect_delay()
            logger.debug('Ynison: переподключение через %.2f с после ошибки: %r', delay, error)
            with contextlib.suppress(asyncio.TimeoutError):
                _ = await wait_for(stop.wait(), delay)

    async def _fetch_redirect(self, stop: asyncio.Event) -> RedirectResponse:
        connection = await self._open(
            _transport.open_async(self._redirect_uri(), self._get_headers(), self._get_subprotocols()), stop
        )
        if stop.is_set():
            await connection.close()
            raise YnisonConnectionClosedError('Клиент отключён')

        self._redirect_connection = connection
        try:
            message = await wait_for(connection.recv(), self._REDIRECT_TIMEOUT)
        except asyncio.TimeoutError as e:
            raise YnisonTimeoutError('Сервис редиректа Ynison не ответил вовремя') from e
        finally:
            self._redirect_connection = None
            # close handshake редиректа идёт параллельно с подключением к state-хосту
            close_task = asyncio.ensure_future(_close_connection(connection))
            self._background_tasks.add(close_task)
            close_task.add_done_callback(self._background_tasks.discard)

        if not isinstance(message, str):
            raise YnisonError('Сервис редиректа Ynison прислал бинарный фрейм')
        return self._parse_redirect_frame(message)

    async def _open(
        self, connecting: Awaitable[_transport.AsyncConnection], stop: asyncio.Event
    ) -> _transport.AsyncConnection:
        opening = asyncio.ensure_future(connecting)
        stopping = asyncio.ensure_future(stop.wait())
        try:
            _ = await asyncio.wait({opening, stopping}, return_when=asyncio.FIRST_COMPLETED)
        except asyncio.CancelledError:
            opening.add_done_callback(_drop_connection)
            _ = opening.cancel()
            raise
        finally:
            _ = stopping.cancel()

        if opening.done():
            return opening.result()

        opening.add_done_callback(_drop_connection)
        _ = opening.cancel()
        _ = await asyncio.wait({opening}, timeout=_CLOSE_TIMEOUT)
        raise YnisonConnectionClosedError('Клиент отключён')

    async def _serve(self, redirect: RedirectResponse, stop: asyncio.Event) -> None:
        ping_interval, ping_timeout = self._ping_params(redirect)
        connection = await self._open(
            _transport.open_async(
                self._state_uri(redirect),
                self._get_headers(),
                self._get_subprotocols(redirect),
                ping_interval=ping_interval,
                ping_timeout=ping_timeout,
            ),
            stop,
        )
        try:
            if stop.is_set():
                return
            async with self._get_session_lock():
                self._connection = connection
                for payload in self._session.connect():
                    await self._send_payload(payload)
            async for message in connection:
                if isinstance(message, str):
                    await self._dispatch(message)
        finally:
            self._connection = None
            try:
                await _close_connection(connection)
            finally:
                await self._lose_connection()

    async def _lose_connection(self) -> None:
        if self._ready is not None:
            self._ready.clear()

        async with self._get_session_lock():
            self._unanswered_count = self._session.get_unanswered_count()
            await self._apply(self._session.lose_connection())

    async def _dispatch(self, message: str) -> None:
        try:
            async with self._get_session_lock():
                update = self._decode_frame(message)
                output = self._session.receive(update)
                await self._apply(output)
        except YnisonError as e:
            if self._ends_connection(e):
                raise
            self._session.reject_edits(e)
            self._remember_error(e)
            await self._emit_error(e)
            return

        if self._ready is not None:
            self._ready.set()
        if output.build is not None:
            self._start_build(output.build)
        if isinstance(update.message, ynison_state.PutYnisonStateResponse):
            for listener in list(self._state_listeners):
                await _invoke_listener(listener, update.message, 'state')

        if self._first_state is not None:
            self._first_state.set()

    async def _emit_error(self, error: YnisonError) -> None:
        for listener in list(self._error_listeners):
            await _invoke_listener(listener, error, 'error')

    async def send(self, request: ynison_state.PutYnisonStateRequest) -> None:
        """Отправляет произвольный запрос по state websocket'у.

        Args:
            request: Готовый :class:`PutYnisonStateRequest`; обычно собирается
                через билдеры из :mod:`yandex_music.ynison.messages`.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет или оно закрыто.
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если клиент подключён по протоколу v2.
        """
        connection = self._connection
        if connection is None:
            raise self._no_connection_error()
        try:
            await connection.send(self._dump_request(request))
        except _transport.ConnectionClosed as e:
            raise YnisonConnectionClosedError(f'Соединение с Ynison закрыто: {e}') from e

    async def play(self) -> None:
        """Продолжает воспроизведение на активном устройстве.

        То же, что :meth:`resume`.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        await self.resume()

    async def pause(self) -> None:
        """Ставит воспроизведение на паузу на активном устройстве.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = await self._execute(PauseCommand())

    async def resume(self) -> None:
        """Снимает паузу на активном устройстве.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = await self._execute(PlayCommand())

    async def next_track(self) -> None:
        """Переключает на следующий трек в очереди (с учётом перемешивания).

        Raises:
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если текущий трек последний.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = await self._execute(NextTrackCommand())

    async def previous_track(self, force: bool = True) -> None:
        """Переключает на предыдущий трек в очереди (с учётом перемешивания).

        Args:
            force: Переключать всегда. Иначе трек, который играет дольше порога, перематывается в начало.

        Raises:
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если текущий трек первый.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = await self._execute(PreviousTrackCommand(force=force))

    async def seek(self, position_ms: int) -> None:
        """Перематывает текущий трек.

        Args:
            position_ms: Новая позиция в миллисекундах.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(SeekCommand(position_ms))

    async def set_speed(self, speed: float) -> None:
        """Меняет скорость воспроизведения.

        Args:
            speed: Скорость больше нуля, где `1.0` это обычная.

        Raises:
            :obj:`ValueError`: Если скорость не конечное число больше нуля.
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(SetSpeedCommand(speed))

    async def play_index(self, index: int, expected: Optional[Queue] = None) -> None:
        """Запускает трек очереди по индексу.

        Args:
            index: Индекс в исходном порядке :attr:`yandex_music.ynison.playback.Queue.items`.
            expected: Очередь, в которой выбран индекс. Если очередь уже другая, команда не выполняется.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь отличается от `expected`.
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекса нет в очереди.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(PlayIndexCommand(index), expected)

    async def set_repeat(self, repeat_mode: RepeatMode) -> None:
        """Меняет режим повтора.

        Args:
            repeat_mode: Новый режим.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(SetRepeatCommand(repeat_mode))

    async def set_shuffle(self, enabled: bool) -> None:
        """Включает или выключает перемешивание. Текущий трек не меняется.

        Args:
            enabled: Включить ли перемешивание.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(SetShuffleCommand(enabled))

    async def add_tracks(
        self, tracks: Sequence[QueueItem], at: Optional[int] = None, expected: Optional[Queue] = None
    ) -> None:
        """Добавляет треки в очередь.

        Args:
            tracks: Треки, см. :meth:`yandex_music.ynison.playback.QueueItem.from_track`.
            at: Индекс в исходном порядке, перед которым вставить. По умолчанию конец очереди.
            expected: Очередь, для которой выбрано место. Если её уже заменили, команда не выполняется.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь отличается от `expected`.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(AddTracksCommand(tuple(tracks), at), expected)

    async def remove_items(self, indices: Sequence[int], expected: Optional[Queue] = None) -> None:
        """Удаляет треки из очереди за одну правку.

        Args:
            indices: Индексы в исходном порядке до правки.
            expected: Очередь, в которой выбраны индексы. Если очередь уже другая, команда не выполняется.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь отличается от `expected`.
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекса нет в очереди.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(RemoveItemsCommand(tuple(indices)), expected)

    async def move_item(self, from_index: int, to_index: int, expected: Optional[Queue] = None) -> None:
        """Перемещает трек очереди.

        Args:
            from_index: Индекс трека в исходном порядке до правки.
            to_index: Индекс этого же трека после правки.
            expected: Очередь, в которой выбраны индексы. Если очередь уже другая, команда не выполняется.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь отличается от `expected`.
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекса нет в очереди.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._execute(MoveItemCommand(from_index, to_index), expected)

    async def play_queue(self, queue: Queue, position_ms: int = 0, paused: bool = False) -> None:
        """Заменяет очередь и запускает её.

        Плеер, который запускает очередь, когда активного устройства нет, сам становится активным.

        Args:
            queue: Новая очередь, см. :meth:`yandex_music.ynison.playback.Queue.from_items`.
            position_ms: Начальная позиция в миллисекундах.
            paused: Начать ли на паузе.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        self._build_number += 1
        _ = await self._execute(PlayQueueCommand(queue, position_ms, paused))

    async def start(self, source: Source, options: Optional[StartOptions] = None) -> None:
        """Запускает альбом, плейлист, артиста, волну, генеративную станцию, клипы или FM-радио.

        Если протокол не умеет запускать источники, очередь собирает `queue_provider`.

        Args:
            source: Источник.
            options: Настройки запуска.

        Raises:
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если источник некому собрать.
            :class:`yandex_music.exceptions.YnisonConflictError`: Если, пока очередь собиралась, запущена
                другая очередь или сменилось активное устройство. Те же треки, запущенные на другом
                устройстве из другого источника, тоже считаются другой очередью.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        command = self._make_start_command(source, options)
        output = await self._execute(command)

        if output.build is not None:
            await self._build_queue(command, self._open_build())

    async def transfer_to(self, device_id: str) -> None:
        """Передаёт воспроизведение другому устройству.

        Args:
            device_id: Идентификатор устройства из :attr:`yandex_music.ynison.playback.PlaybackState.devices`.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если устройства нет или оно не играет звук.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = await self._command(lambda: self._session.transfer_to(device_id), must_be_online=True)

    async def set_volume(self, volume: float, target_device_id: Optional[str] = None) -> None:
        """Устанавливает громкость на указанном или активном устройстве.

        Args:
            volume: Громкость в диапазоне [0.0; 1.0]; значения вне диапазона обрезаются.
            target_device_id: Идентификатор устройства. По умолчанию активное устройство.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если устройство не указано
                и активного нет.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        if self._uses_legacy_commands():
            async with self._get_session_lock():
                request = self._build_set_volume_request(volume, target_device_id)
                await self.send(request)
                self._session.remember_volume(volume, request.update_volume_info.device_id, request.rid)
            return

        _ = await self._command(
            lambda: self._session.set_volume(volume, target_device_id),
            must_be_online=self._is_foreign_device(target_device_id),
        )

    async def _execute(self, command: Command, expected: Optional[Queue] = None) -> SessionOutput:
        async with self._get_session_lock():
            request = self._build_legacy_request(command)
            if request is not None:
                await self.send(request)
                output = self._mirror_request(command, request)
                self._schedule(output.calls)
                return output

        return await self._command(lambda: self._session.execute(command, expected))

    async def _command(self, action: Callable[[], SessionOutput], must_be_online: bool = False) -> SessionOutput:
        await self._wait_ready(must_be_online)

        async with self._get_session_lock():
            if not self._can_execute(must_be_online):
                raise self._interrupted_error()

            return await self._perform_locked(action, must_be_online)

    async def _perform(self, action: Callable[[], SessionOutput]) -> SessionOutput:
        async with self._get_session_lock():
            return await self._perform_locked(action)

    async def _perform_locked(self, action: Callable[[], SessionOutput], must_be_online: bool = False) -> SessionOutput:
        try:
            output = action()
        except YnisonError:
            await self._apply(self._session.take_held_output())
            raise
        await self._apply(output, is_strict=must_be_online or not self._session.is_active)

        return output

    async def _apply(self, output: SessionOutput, is_strict: bool = False) -> None:
        try:
            for payload in output.payloads:
                await self._send_payload(payload)
        except YnisonConnectionClosedError as e:
            if is_strict and self._session.abandon(output):
                raise
            logger.debug('Ynison: правка будет отправлена после переподключения: %r', e)
        finally:
            self._schedule(output.calls)
            if output.extend is not None:
                self._start_extension(output.extend, output.extend_delay_sec)

    async def _send_payload(self, payload: Payload) -> None:
        connection = self._connection
        if connection is None:
            raise self._no_connection_error()
        try:
            await connection.send(self._dump_payload(payload))
        except _transport.ConnectionClosed as e:
            raise YnisonConnectionClosedError(f'Соединение с Ynison закрыто: {e}') from e

    async def _build_queue(self, command: StartCommand, build: _Build) -> None:
        if self._queue_provider is None:
            raise YnisonUnsupportedError('Для запуска источника нужен queue_provider')
        if self._is_build_cancelled(build):
            return

        self._check_build(build)
        building = asyncio.ensure_future(self._queue_provider.build(command.source, command.options))
        if self._building is not None:
            _ = self._building.cancel()
        self._building = building

        try:
            queue = await self._wait_queue(building, build)
            if queue is not None:
                play = self._make_play_command(command, queue)
                _ = await self._command(lambda: self._execute_built(build, play))
        except YnisonConnectionClosedError:
            if not self._is_build_cancelled(build):
                raise

    async def _wait_queue(self, building: 'asyncio.Future[Queue]', build: _Build) -> Optional[Queue]:
        try:
            queue = await _wait_provider(building)
        except Exception as e:
            if self._is_build_cancelled(build):
                if not building.cancelled():
                    logger.warning('Ynison: queue_provider завершился ошибкой после отмены запуска: %r', e)
                return None
            if isinstance(e, YnisonError):
                self._check_build(build)
            raise

        return queue if not self._is_build_cancelled(build) else None

    async def _build_forwarded_queue(self, command: StartCommand, build: _Build) -> None:
        try:
            await self._build_queue(command, build)
        except YnisonConflictError as e:
            conflict = e
            _ = await self._perform(lambda: self._session.emit_error(conflict))
        except Exception as e:  # noqa: BLE001
            await self._report_provider_error(e)

    async def _extend_queue(self, queue: Queue) -> None:
        items: Sequence[QueueItem] = ()
        try:
            if self._queue_provider is not None:
                items = await _wait_provider(asyncio.ensure_future(self._queue_provider.extend(queue)))
        except Exception as e:  # noqa: BLE001
            await self._report_provider_error(e)
            if is_connection_error(e):
                _ = await self._perform(lambda: self._session.fail_extension(queue))
                return

        _ = await self._perform(lambda: self._session.extend_queue(queue, items))

    async def _report_provider_error(self, error: Exception) -> None:
        logger.warning('Ynison: queue_provider завершился ошибкой: %r', error)
        failure = YnisonError(f'queue_provider завершился ошибкой: {error!r}')
        failure.__cause__ = error
        _ = await self._perform(lambda: self._session.emit_error(failure))

    async def _invoke_call(self, call: Call) -> None:
        try:
            result = call.invoke()
            if inspect.isawaitable(result):
                await self._wait_call(call, result)
        except Exception as e:  # noqa: BLE001
            logger.exception('Ynison: исключение в вызове %s', call.kind.value)
            error = e
            _ = await self._perform(lambda: self._session.fail_call(call, error))
            return

        async with self._get_session_lock():
            self._session.finish_call(call)

    async def _wait_call(self, call: Call, result: Awaitable[object]) -> None:
        task = asyncio.ensure_future(result)
        if call.kind is CallKind.LOAD:
            self._loading = task

        try:
            _ = await asyncio.wait({task})
        except asyncio.CancelledError:
            _ = task.cancel()
            raise
        finally:
            self._loading = None

        if not task.cancelled():
            _ = task.result()
        elif self._stop is None or not self._stop.is_set():
            raise YnisonError(f'Вызов {call.kind.value} отменён приложением')

    def _get_session_lock(self) -> asyncio.Lock:
        if self._session_lock is None:
            self._session_lock = asyncio.Lock()

        return self._session_lock

    async def _wait_ready(self, must_be_online: bool = False) -> None:
        if self._can_execute(must_be_online):
            return
        if not self._running or self._ready is None:
            raise self._no_connection_error()
        if self._loop_task is asyncio.current_task():
            raise self._interrupted_error()

        try:
            _ = await wait_for(self._ready.wait(), self._READY_TIMEOUT)
        except asyncio.TimeoutError as e:
            raise self._not_ready_error() from e

    @override
    def _schedule(self, calls: Sequence[Call]) -> None:
        for call in calls:
            self._calls.push(call)

        if len(calls) > 0:
            _ = self._start_dispatcher()

    def _start_dispatcher(self) -> 'asyncio.Task[None]':
        if self._dispatcher is None or self._dispatcher.done():
            self._dispatcher = asyncio.ensure_future(self._dispatch_calls())

        return self._dispatcher

    async def _dispatch_calls(self) -> None:
        call = self._calls.pop()
        while call is not None:
            try:
                await self._invoke_call(call)
            except Exception as e:  # noqa: BLE001
                logger.exception('Ynison: вызов %s не завершён', call.kind.value)
                self._schedule(self._session.emit_error(self._make_send_error(call, e)).calls)
            call = self._calls.pop()

    async def _finish_calls(self) -> None:
        dispatcher = self._start_dispatcher()
        _ = await asyncio.wait({dispatcher}, timeout=_SESSION_CLEANUP_TIMEOUT)

        if dispatcher.cancelled():
            _ = await asyncio.wait({self._start_dispatcher()}, timeout=_SESSION_CLEANUP_TIMEOUT)

    def _start_extension(self, queue: Queue, delay_sec: int = 0) -> None:
        self._start_provider_task(self._run_extension(queue, delay_sec))

    async def _run_extension(self, queue: Queue, delay_sec: int) -> None:
        if delay_sec > 0:
            await asyncio.sleep(delay_sec)
            if not self._session.needs_extension(queue):
                return

        await self._extend_queue(queue)

    def _start_build(self, command: StartCommand) -> None:
        self._start_provider_task(self._build_forwarded_queue(command, self._open_build()))

    def _start_provider_task(self, coroutine: Coroutine[object, object, None]) -> None:
        task = asyncio.ensure_future(coroutine)
        self._provider_tasks.add(task)
        task.add_done_callback(self._provider_tasks.discard)
