"""Синхронный клиент Ynison."""

import contextlib
import inspect
import socket
import threading
from concurrent.futures import CancelledError, Future
from typing import Callable, Generator, List, Optional, Sequence, TypeVar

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
from yandex_music.ynison._base import PayloadT, _Build, _YnisonClientBase, is_connection_error, logger
from yandex_music.ynison._core.calls import Call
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
from yandex_music.ynison._core.events import ListenerRegistry
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._protocol.base import Payload
from yandex_music.ynison._protocol.selection import ProtocolName
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.models.ynison_redirect import RedirectResponse
from yandex_music.ynison.playback import Queue, QueueItem, QueueProvider, RepeatMode, Source, StartOptions

StateListener = Callable[[ynison_state.PutYnisonStateResponse], None]

_SESSION_CLEANUP_TIMEOUT = 2.0
_CLOSE_TIMEOUT = 1.0

_PayloadT = TypeVar('_PayloadT')


def _invoke_listener(listener: Callable[[_PayloadT], object], payload: _PayloadT, kind: str) -> None:
    try:
        _ = listener(payload)
    except Exception:  # noqa: BLE001
        logger.exception('Ynison: исключение в %s listener %r', kind, listener)


def _close_connection(connection: _transport.SyncConnection) -> None:
    closer = threading.Thread(target=connection.close, name='ynison-close', daemon=True)
    closer.start()
    closer.join(timeout=_CLOSE_TIMEOUT)

    if closer.is_alive():
        with contextlib.suppress(OSError):
            connection.socket.shutdown(socket.SHUT_RDWR)
        connection.socket.close()


def _open_connection(
    open_connection: Callable[[], _transport.SyncConnection], opening: 'Future[_transport.SyncConnection]'
) -> None:
    try:
        connection = open_connection()
    except BaseException as e:  # noqa: BLE001
        if opening.set_running_or_notify_cancel():
            opening.set_exception(e)
        return

    if opening.set_running_or_notify_cancel():
        opening.set_result(connection)
    else:
        connection.close()


class YnisonClient(_YnisonClientBase[StateListener]):
    """Синхронный клиент Ynison.

    Блокирующий websocket-клиент для подписки на состояние плеера Яндекс Музыки
    и управления воспроизведением. Под капотом получает у сервиса редиректа
    персональный хост и держит к нему постоянное соединение. При обрыве
    соединения клиент сам переподключается (каждый раз заново проходя редирект),
    выдерживая паузы, которые рекомендует сервер.

    Для разовых сценариев используйте контекстный менеджер :meth:`session`
    или функции из :mod:`yandex_music.ynison.simple`.

    Note:
        Один `device_id` может использоваться только одним живым подключением:
        новое подключение с тем же идентификатором вытесняет старое, и старое
        завершается с :class:`yandex_music.exceptions.YnisonDeviceDisplacedError`.

    Пример:
        >>> with YnisonClient(token).session() as client:
        ...     print(client.current_playable)
        ...     client.next_track()
    """

    def __init__(
        self,
        token: str,
        device_id: Optional[str] = None,
        device_title: str = messages.DEFAULT_DEVICE_TITLE,
        max_reconnect_attempts: Optional[int] = None,
        json_backend: Optional[JsonBackend] = None,
        queue_provider: Optional[QueueProvider] = None,
        protocol: ProtocolName = 'v1',
        report_unknown_fields: bool = False,
        on_schema_mismatch: Optional[SchemaMismatchHandler] = None,
    ) -> None:
        """Создаёт клиента. Подключение выполняется вызовом :meth:`connect` или :meth:`session`.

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
            on_schema_mismatch: Функция, которая получает отчёт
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
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._session_lock = threading.RLock()
        self._calls_lock = threading.Lock()
        self._dispatcher: Optional[threading.Thread] = None
        self._loop_thread: Optional[threading.Thread] = None
        self._opening: Optional[Future[_transport.SyncConnection]] = None
        self._connection: Optional[_transport.SyncConnection] = None
        self._redirect_connection: Optional[_transport.SyncConnection] = None
        self._first_state: Optional[threading.Event] = None

    @override
    def on_state(self, listener: StateListener) -> StateListener:
        """Регистрирует listener, вызываемый на каждый фрейм состояния.

        Можно использовать как декоратор. Listener вызывается из потока receive-loop'а.
        Исключения listener'а логируются в логгер `yandex_music.ynison` и не прерывают приём фреймов.

        Args:
            listener: Синхронный callable, принимающий
                :class:`yandex_music.ynison.models.ynison_state.PutYnisonStateResponse`.

        Returns:
            Тот же listener (для удобства использования как декоратор).

        Raises:
            :class:`TypeError`: Если передана корутинная функция. Для них используйте :class:`YnisonClientAsync`.
        """
        if inspect.iscoroutinefunction(listener):
            raise TypeError("YnisonClient не поддерживает асинхронные listener'ы; используйте YnisonClientAsync")
        return super().on_state(listener)

    def _begin(self) -> None:
        with self._session_lock, self._lock:
            if self._running:
                raise YnisonError('Клиент уже подключён; вызовите disconnect() перед повторным подключением')
            self._running = True
            self._stop.clear()
            self._ready.clear()
            self._reset_connection_state()

    def _end(self) -> None:
        with self._session_lock:
            with self._lock:
                is_resumable = not self._stop.is_set() and self._is_resumable()
                self._running = False
                self._connection = None
                self._redirect_connection = None

            self._apply(self._session.stop(is_resumable))

        with self._calls_lock:
            dispatcher = self._dispatcher
        if dispatcher is not None and dispatcher is not threading.current_thread():
            dispatcher.join(timeout=_SESSION_CLEANUP_TIMEOUT)

    def connect(self) -> None:
        """Блокирующий цикл подключения.

        Получает редирект, подключается к state-хосту и обрабатывает входящие фреймы.
        При потере соединения переподключается. Возвращает управление после :meth:`disconnect`.
        Прерывание через :class:`KeyboardInterrupt` останавливает клиента так же, как :meth:`disconnect`.
        Если обработчик плеера в этот момент занят дольше двух секунд, метод завершится раньше, чем обработчик
        получит `stop`.
        До первого состояния от сервера `connection_state` остаётся `CONNECTING`, сколько бы сервер ни молчал.

        Пример:
            >>> client = YnisonClient(token)
            >>> threading.Thread(target=client.connect, daemon=True).start()

        Raises:
            :class:`yandex_music.exceptions.YnisonUnauthorizedError`: Неверный или истёкший токен.
            :class:`yandex_music.exceptions.YnisonDeviceDisplacedError`: Подключился другой клиент
                с тем же `device_id`.
            :class:`yandex_music.exceptions.YnisonProtocolError`: Сервер не поддерживает выбранную версию протокола.
            :class:`yandex_music.exceptions.YnisonError`: Клиент уже запущен, или превышен
                `max_reconnect_attempts` (выбрасывается последняя ошибка соединения).
        """
        self._begin()
        self._work()

    def disconnect(self) -> None:
        """Останавливает подключение.

        :meth:`connect` вернёт управление в ближайшее время. Повторный вызов ничего не делает.
        После отключения клиента можно подключить заново.
        """
        with self._lock:
            if not self._running:
                return
            self._stop.set()
            connections = [self._redirect_connection, self._connection]
            if self._opening is not None:
                _ = self._opening.cancel()

        for connection in connections:
            if connection is not None:
                with contextlib.suppress(Exception):
                    _close_connection(connection)

    @contextlib.contextmanager
    def session(self, timeout: float = 10.0) -> Generator[Self, None, None]:
        """Контекстный менеджер для подключения на время блока.

        Запускает :meth:`connect` в фоновом потоке, ждёт первый фрейм состояния
        и отдаёт клиента с заполненным :attr:`latest_state`. По выходу из блока
        отключается и дожидается завершения потока.

        Args:
            timeout: Максимальное время ожидания начального фрейма, в секундах.

        Yields:
            :obj:`yandex_music.ynison.YnisonClient`: Этот же клиент, уже с загруженным состоянием.

        Raises:
            :class:`yandex_music.exceptions.YnisonTimeoutError`: Если начальный фрейм не пришёл за `timeout` секунд.
            :class:`yandex_music.exceptions.YnisonUnauthorizedError`: Неверный или истёкший токен.
            :class:`yandex_music.exceptions.YnisonError`: Любая другая терминальная ошибка подключения.
        """
        self._begin()
        ready = threading.Event()
        failures: List[BaseException] = []

        def run() -> None:
            try:
                self._work()
            except BaseException as e:  # noqa: BLE001
                failures.append(e)
            finally:
                ready.set()

        self._first_state = ready
        thread = threading.Thread(target=run, name='ynison-connect', daemon=True)
        thread.start()

        try:
            if not ready.wait(timeout):
                raise YnisonTimeoutError(f'Превышено время ожидания начального состояния ({timeout}с)') from (
                    self._last_error
                )
            if len(failures) > 0:
                raise failures[0]
            if not self._has_state:
                raise YnisonConnectionClosedError('Соединение закрыто до получения начального состояния')

            yield self
        finally:
            self._first_state = None
            self.disconnect()
            thread.join(timeout=_SESSION_CLEANUP_TIMEOUT)

    def _work(self) -> None:
        try:
            self._run()
        except (KeyboardInterrupt, SystemExit):
            self._stop.set()
            raise
        finally:
            self._end()

    def _run(self) -> None:
        self._loop_thread = threading.current_thread()
        with self._session_lock:
            self._apply(self._session.start())

        while not self._stop.is_set():
            self._prepare_attempt()
            try:
                self._serve(self._fetch_redirect())
                error: YnisonError = self._make_loss_error('Сервер закрыл соединение')
            except (YnisonError, OSError, _transport.WebSocketException) as e:
                if self._stop.is_set():
                    return
                error = self._to_reconnectable_error(e)
            if self._stop.is_set():
                return

            with self._session_lock:
                if self._fall_back(error):
                    continue

            self._remember_error(error)
            self._emit_error(error)
            delay = self._next_reconnect_delay()
            logger.debug('Ynison: переподключение через %.2f с после ошибки: %r', delay, error)
            if self._stop.wait(delay):
                return

    def _fetch_redirect(self) -> RedirectResponse:
        connection = self._open(
            lambda: _transport.open_sync(self._redirect_uri(), self._get_headers(), self._get_subprotocols())
        )
        with self._lock:
            stopped = self._stop.is_set()
            if not stopped:
                self._redirect_connection = connection
        if stopped:
            connection.close()
            raise YnisonConnectionClosedError('Клиент отключён')
        try:
            message = connection.recv(timeout=self._REDIRECT_TIMEOUT)
        except TimeoutError as e:
            raise YnisonTimeoutError('Сервис редиректа Ynison не ответил вовремя') from e
        finally:
            with self._lock:
                self._redirect_connection = None
            # close handshake редиректа идёт параллельно с подключением к state-хосту
            threading.Thread(target=connection.close, name='ynison-redirect-close', daemon=True).start()

        if not isinstance(message, str):
            raise YnisonError('Сервис редиректа Ynison прислал бинарный фрейм')
        return self._parse_redirect_frame(message)

    def _open(self, open_connection: Callable[[], _transport.SyncConnection]) -> _transport.SyncConnection:
        opening: Future[_transport.SyncConnection] = Future()
        with self._lock:
            if self._stop.is_set():
                raise YnisonConnectionClosedError('Клиент отключён')
            self._opening = opening

        threading.Thread(
            target=_open_connection, args=(open_connection, opening), name='ynison-open', daemon=True
        ).start()
        try:
            return opening.result()
        except CancelledError:
            raise YnisonConnectionClosedError('Клиент отключён') from None
        finally:
            _ = opening.cancel()
            with self._lock:
                self._opening = None

    def _serve(self, redirect: RedirectResponse) -> None:
        ping_interval, ping_timeout = self._ping_params(redirect)
        connection = self._open(
            lambda: _transport.open_sync(
                self._state_uri(redirect),
                self._get_headers(),
                self._get_subprotocols(redirect),
                ping_interval=ping_interval,
                ping_timeout=ping_timeout,
            )
        )
        with connection:
            with self._lock:
                if self._stop.is_set():
                    return
                self._connection = connection
            try:
                _transport.start_sync_keepalive(connection, ping_interval, ping_timeout)
                with self._session_lock:
                    for payload in self._session.connect():
                        self._send_payload(payload)
                for message in connection:
                    if isinstance(message, str):
                        self._dispatch(message)
            finally:
                with self._lock:
                    self._connection = None
                self._lose_connection()

    def _lose_connection(self) -> None:
        self._ready.clear()

        with self._session_lock:
            self._unanswered_count = self._session.get_unanswered_count()
            self._apply(self._session.lose_connection())

    def _dispatch(self, message: str) -> None:
        try:
            with self._session_lock:
                update = self._decode_frame(message)
                output = self._session.receive(update)
                self._apply(output)
        except YnisonError as e:
            if self._ends_connection(e):
                raise
            with self._session_lock:
                self._session.reject_edits(e)
            self._remember_error(e)
            self._emit_error(e)
            return

        self._ready.set()
        if output.build is not None:
            self._start_build(output.build)
        if isinstance(update.message, ynison_state.PutYnisonStateResponse):
            for listener in list(self._state_listeners):
                _invoke_listener(listener, update.message, 'state')

        first_state = self._first_state
        if first_state is not None:
            first_state.set()

    def _emit_error(self, error: YnisonError) -> None:
        for listener in list(self._error_listeners):
            _invoke_listener(listener, error, 'error')

    def send(self, request: ynison_state.PutYnisonStateRequest) -> None:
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
            connection.send(self._dump_request(request))
        except _transport.ConnectionClosed as e:
            raise YnisonConnectionClosedError(f'Соединение с Ynison закрыто: {e}') from e

    def play(self) -> None:
        """Продолжает воспроизведение на активном устройстве.

        То же, что :meth:`resume`.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        self.resume()

    def pause(self) -> None:
        """Ставит воспроизведение на паузу на активном устройстве.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = self._execute(PauseCommand())

    def resume(self) -> None:
        """Снимает паузу на активном устройстве.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = self._execute(PlayCommand())

    def next_track(self) -> None:
        """Переключает на следующий трек в очереди (с учётом перемешивания).

        Raises:
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если текущий трек последний.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = self._execute(NextTrackCommand())

    def previous_track(self, force: bool = True) -> None:
        """Переключает на предыдущий трек в очереди (с учётом перемешивания).

        Args:
            force: Переключать всегда. Иначе трек, который играет дольше порога, перематывается в начало.

        Raises:
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если текущий трек первый.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединение закрыто.
        """
        _ = self._execute(PreviousTrackCommand(force=force))

    def seek(self, position_ms: int) -> None:
        """Перематывает текущий трек.

        Args:
            position_ms: Новая позиция в миллисекундах.

        Raises:
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._execute(SeekCommand(position_ms))

    def set_speed(self, speed: float) -> None:
        """Меняет скорость воспроизведения.

        Args:
            speed: Скорость больше нуля, где `1.0` это обычная.

        Raises:
            :obj:`ValueError`: Если скорость не конечное число больше нуля.
            :class:`yandex_music.exceptions.YnisonNoActiveDeviceError`: Если нет активного устройства.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._execute(SetSpeedCommand(speed))

    def play_index(self, index: int, expected: Optional[Queue] = None) -> None:
        """Запускает трек очереди по индексу.

        Args:
            index: Индекс в исходном порядке :attr:`yandex_music.ynison.playback.Queue.items`.
            expected: Очередь, в которой выбран индекс. Если очередь уже другая, команда не выполняется.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь отличается от `expected`.
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекса нет в очереди.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._execute(PlayIndexCommand(index), expected)

    def set_repeat(self, repeat_mode: RepeatMode) -> None:
        """Меняет режим повтора.

        Args:
            repeat_mode: Новый режим.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._execute(SetRepeatCommand(repeat_mode))

    def set_shuffle(self, enabled: bool) -> None:
        """Включает или выключает перемешивание. Текущий трек не меняется.

        Args:
            enabled: Включить ли перемешивание.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._execute(SetShuffleCommand(enabled))

    def add_tracks(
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
        _ = self._execute(AddTracksCommand(tuple(tracks), at), expected)

    def remove_items(self, indices: Sequence[int], expected: Optional[Queue] = None) -> None:
        """Удаляет треки из очереди за одну правку.

        Args:
            indices: Индексы в исходном порядке до правки.
            expected: Очередь, в которой выбраны индексы. Если очередь уже другая, команда не выполняется.

        Raises:
            :class:`yandex_music.exceptions.YnisonConflictError`: Если очередь отличается от `expected`.
            :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекса нет в очереди.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._execute(RemoveItemsCommand(tuple(indices)), expected)

    def move_item(self, from_index: int, to_index: int, expected: Optional[Queue] = None) -> None:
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
        _ = self._execute(MoveItemCommand(from_index, to_index), expected)

    def play_queue(self, queue: Queue, position_ms: int = 0, paused: bool = False) -> None:
        """Заменяет очередь и запускает её.

        Плеер, который запускает очередь, когда активного устройства нет, сам становится активным.

        Args:
            queue: Новая очередь, см. :meth:`yandex_music.ynison.playback.Queue.from_items`.
            position_ms: Начальная позиция в миллисекундах.
            paused: Начать ли на паузе.

        Raises:
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        with self._session_lock:
            self._build_number += 1
        _ = self._execute(PlayQueueCommand(queue, position_ms, paused))

    def start(self, source: Source, options: Optional[StartOptions] = None) -> None:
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
        output = self._execute(command)

        if output.build is not None:
            with self._session_lock:
                build = self._open_build()
            self._build_queue(command, build)

    def transfer_to(self, device_id: str) -> None:
        """Передаёт воспроизведение другому устройству.

        Args:
            device_id: Идентификатор устройства из :attr:`yandex_music.ynison.playback.PlaybackState.devices`.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если устройства нет или оно не играет звук.
            :class:`yandex_music.exceptions.YnisonConnectionClosedError`: Если соединения нет.
        """
        _ = self._command(lambda: self._session.transfer_to(device_id), must_be_online=True)

    def set_volume(self, volume: float, target_device_id: Optional[str] = None) -> None:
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
            with self._session_lock:
                request = self._build_set_volume_request(volume, target_device_id)
                self.send(request)
                self._session.remember_volume(volume, request.update_volume_info.device_id, request.rid)
            return

        _ = self._command(
            lambda: self._session.set_volume(volume, target_device_id),
            must_be_online=self._is_foreign_device(target_device_id),
        )

    def _execute(self, command: Command, expected: Optional[Queue] = None) -> SessionOutput:
        with self._session_lock:
            request = self._build_legacy_request(command)
            if request is not None:
                self.send(request)
                output = self._mirror_request(command, request)
                self._schedule(output.calls)
                return output

        return self._command(lambda: self._session.execute(command, expected))

    def _command(self, action: Callable[[], SessionOutput], must_be_online: bool = False) -> SessionOutput:
        self._wait_ready(must_be_online)

        with self._session_lock:
            if not self._can_execute(must_be_online):
                raise self._interrupted_error()

            return self._perform(action, must_be_online)

    def _perform(self, action: Callable[[], SessionOutput], must_be_online: bool = False) -> SessionOutput:
        with self._session_lock:
            try:
                output = action()
            except YnisonError:
                self._apply(self._session.take_held_output())
                raise
            self._apply(output, is_strict=must_be_online or not self._session.is_active)

        return output

    def _apply(self, output: SessionOutput, is_strict: bool = False) -> None:
        try:
            for payload in output.payloads:
                self._send_payload(payload)
        except YnisonConnectionClosedError as e:
            if is_strict and self._session.abandon(output):
                raise
            logger.debug('Ynison: правка будет отправлена после переподключения: %r', e)
        finally:
            self._schedule(output.calls)
            if output.extend is not None:
                self._start_extension(output.extend, output.extend_delay_sec)

    def _send_payload(self, payload: Payload) -> None:
        connection = self._connection
        if connection is None:
            raise self._no_connection_error()
        try:
            connection.send(self._dump_payload(payload))
        except _transport.ConnectionClosed as e:
            raise YnisonConnectionClosedError(f'Соединение с Ynison закрыто: {e}') from e

    def _build_queue(self, command: StartCommand, build: _Build) -> None:
        if self._queue_provider is None:
            raise YnisonUnsupportedError('Для запуска источника нужен queue_provider')

        try:
            queue = self._queue_provider.build(command.source, command.options)
        except Exception as e:
            if not self._is_build_cancelled(build):
                raise
            logger.warning('Ynison: queue_provider завершился ошибкой после отмены запуска: %r', e)
            return

        try:
            if not self._is_build_cancelled(build):
                _ = self._command(lambda: self._execute_built(build, self._make_play_command(command, queue)))
        except YnisonConnectionClosedError:
            if not self._is_build_cancelled(build):
                raise

    def _build_forwarded_queue(self, command: StartCommand, build: _Build) -> None:
        try:
            self._build_queue(command, build)
        except YnisonConflictError as e:
            conflict = e
            _ = self._perform(lambda: self._session.emit_error(conflict))
        except Exception as e:  # noqa: BLE001
            self._report_provider_error(e)

    def _extend_queue(self, queue: Queue) -> None:
        items: Sequence[QueueItem] = ()
        try:
            if self._queue_provider is not None:
                items = self._queue_provider.extend(queue)
        except Exception as e:  # noqa: BLE001
            self._report_provider_error(e)
            if is_connection_error(e):
                _ = self._perform(lambda: self._session.fail_extension(queue))
                return

        _ = self._perform(lambda: self._session.extend_queue(queue, items))

    def _report_provider_error(self, error: Exception) -> None:
        logger.warning('Ynison: queue_provider завершился ошибкой: %r', error)
        failure = YnisonError(f'queue_provider завершился ошибкой: {error!r}')
        failure.__cause__ = error
        _ = self._perform(lambda: self._session.emit_error(failure))

    def _invoke_call(self, call: Call) -> None:
        try:
            _ = call.invoke()
        except BaseException as e:  # noqa: BLE001
            logger.exception('Ynison: исключение в вызове %s', call.kind.value)
            error = e
            _ = self._perform(lambda: self._session.fail_call(call, error))
            return

        with self._session_lock:
            self._session.finish_call(call)

    @override
    def _add_listener(self, registry: ListenerRegistry[PayloadT], listener: Callable[[PayloadT], object]) -> None:
        if inspect.iscoroutinefunction(listener):
            raise TypeError("Синхронный клиент не поддерживает асинхронные listener'ы")
        super()._add_listener(registry, listener)

    def _wait_ready(self, must_be_online: bool = False) -> None:
        if self._can_execute(must_be_online):
            return
        if not self._running:
            raise self._no_connection_error()
        if self._loop_thread is threading.current_thread():
            raise self._interrupted_error()
        if not self._ready.wait(self._READY_TIMEOUT):
            raise self._not_ready_error()

    @override
    def _schedule(self, calls: Sequence[Call]) -> None:
        if len(calls) == 0:
            return

        with self._calls_lock:
            for call in calls:
                self._calls.push(call)

            if self._dispatcher is None:
                self._dispatcher = threading.Thread(target=self._dispatch_calls, name='ynison-calls', daemon=True)
                self._dispatcher.start()

    def _dispatch_calls(self) -> None:
        call = self._pop_call()
        while call is not None:
            try:
                self._invoke_call(call)
            except Exception as e:  # noqa: BLE001
                logger.exception('Ynison: вызов %s не завершён', call.kind.value)
                self._schedule(self._session.emit_error(self._make_send_error(call, e)).calls)
            call = self._pop_call()

    def _pop_call(self) -> Optional[Call]:
        with self._calls_lock:
            call = self._calls.pop()
            if call is None:
                self._dispatcher = None

            return call

    def _start_extension(self, queue: Queue, delay_sec: int = 0) -> None:
        threading.Thread(target=self._run_extension, args=(queue, delay_sec), name='ynison-extend', daemon=True).start()

    def _run_extension(self, queue: Queue, delay_sec: int) -> None:
        if delay_sec > 0 and (self._stop.wait(delay_sec) or not self._session.needs_extension(queue)):
            return

        self._extend_queue(queue)

    def _start_build(self, command: StartCommand) -> None:
        with self._session_lock:
            build = self._open_build()
        threading.Thread(
            target=self._build_forwarded_queue, args=(command, build), name='ynison-build', daemon=True
        ).start()
