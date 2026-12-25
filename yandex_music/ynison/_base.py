"""Общая часть sync- и async-клиентов Ynison.

Handshake-заголовки, разбор фреймов (включая error-фреймы сервера), слушатели,
политика переподключений и сборка команд управления из последнего состояния.
"""

import asyncio
import logging
import random
import urllib.parse
from contextlib import contextmanager
from dataclasses import replace
from typing import (
    Callable,
    Dict,
    FrozenSet,
    Generator,
    Generic,
    List,
    Mapping,
    NamedTuple,
    Optional,
    Sequence,
    Set,
    Tuple,
    Type,
    TypeVar,
)

from yandex_music.exceptions import (
    BadRequestError,
    NetworkError,
    NotFoundError,
    YnisonConflictError,
    YnisonConnectionClosedError,
    YnisonDeviceDisplacedError,
    YnisonError,
    YnisonNoActiveDeviceError,
    YnisonProtocolError,
    YnisonServerError,
    YnisonUnauthorizedError,
    YnisonUnsupportedError,
)
from yandex_music.utils.json_backend import JsonBackend, get_default_json_backend
from yandex_music.utils.schema_mismatch import SchemaMismatchHandler, report_schema_mismatch
from yandex_music.ynison import _transport, messages, utils
from yandex_music.ynison._core import reconnect
from yandex_music.ynison._core.calls import Call, CallKind, CallQueue
from yandex_music.ynison._core.commands import (
    Command,
    NextTrackCommand,
    PauseCommand,
    PlayCommand,
    PlayQueueCommand,
    PreviousTrackCommand,
    StartCommand,
)
from yandex_music.ynison._core.events import ListenerRegistry, SessionEvents
from yandex_music.ynison._core.output import SessionOutput
from yandex_music.ynison._core.reconnect import ReconnectPolicy, is_rebalance_error
from yandex_music.ynison._core.session import PlayerSession, supports_connection
from yandex_music.ynison._protocol.base import Payload
from yandex_music.ynison._protocol.fallback import ProtocolFallbackError, parse_fallback
from yandex_music.ynison._protocol.parse_error import make_parse_error
from yandex_music.ynison._protocol.selection import ProtocolName, ProtocolSelector
from yandex_music.ynison._protocol.server_update import ServerUpdate
from yandex_music.ynison._protocol.v1 import V1Adapter
from yandex_music.ynison._protocol.v1_queue import decode_version
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.models._unknown_fields import collect_unknown_fields, hide_values
from yandex_music.ynison.models.message import MessageT
from yandex_music.ynison.models.ynison_redirect import RedirectResponse
from yandex_music.ynison.playback import (
    Capability,
    ConnectionState,
    DeviceProfile,
    PlaybackDevice,
    PlaybackState,
    PlayerHandler,
    PlayerSettings,
    Queue,
    RepeatMode,
    Source,
    StartOptions,
)
from yandex_music.ynison.recorder import FrameRecorder

logger = logging.getLogger('yandex_music.ynison')
logger.addHandler(logging.NullHandler())


def is_connection_error(error: Exception) -> bool:
    """Проверяет, что запрос можно повторить: сеть или сервер временно недоступны.

    Args:
        error: Ошибка запроса.

    Returns:
        :obj:`bool`: :obj:`False`, если сервер ответил, что запрос неверный.
    """
    if isinstance(error, (BadRequestError, NotFoundError)):
        return False

    return isinstance(error, (NetworkError, OSError, asyncio.TimeoutError))


ErrorListener = Callable[[YnisonError], object]
PayloadT = TypeVar('PayloadT')
ListenerT = TypeVar('ListenerT', bound=Callable[..., object])
PlaybackListenerT = TypeVar('PlaybackListenerT', bound=Callable[[PlaybackState], object])
QueueListenerT = TypeVar('QueueListenerT', bound=Callable[[Queue], object])
DevicesListenerT = TypeVar('DevicesListenerT', bound=Callable[[Tuple[PlaybackDevice, ...]], object])
ActiveDeviceListenerT = TypeVar('ActiveDeviceListenerT', bound=Callable[[Optional[PlaybackDevice]], object])
ConnectionListenerT = TypeVar('ConnectionListenerT', bound=Callable[[ConnectionState], object])

is_terminal_error = reconnect.is_terminal_error

_GRPC_UNAUTHENTICATED = 16
_GRPC_PERMISSION_DENIED = 7
_ERROR_CODE_DEVICE_DISPLACED = '400090001'
# Такую же лестницу присылает сервер в `ynison-backoff-millis`.
_DEFAULT_BACKOFF_MS = [0, 1000, 5000, 30000]
_DEFAULT_PING_INTERVAL = 20.0
_DEFAULT_PING_TIMEOUT = 20.0


def _parse_int(value: object) -> Optional[int]:
    if not isinstance(value, (str, bytes, int, float)):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _parse_backoff(value: object) -> List[int]:
    if not isinstance(value, str):
        return []
    result = [_parse_int(part) for part in value.split(':')]
    return [part for part in result if part is not None]


def parse_server_error(payload: Dict[str, object]) -> YnisonServerError:
    """Превращает error-фрейм сервера в исключение подходящего класса.

    Args:
        payload: Содержимое ключа `error` из JSON-фрейма.

    Returns:
        :class:`yandex_music.exceptions.YnisonServerError`: Исключение (не выброшенное).
    """
    raw_details = payload.get('details')
    if not bool(raw_details):
        raw_details = payload.get('extra_headers')
    details: Dict[str, object] = raw_details if isinstance(raw_details, dict) else {}

    raw_message = payload.get('message')
    message = str(raw_message) if bool(raw_message) else 'Неизвестная ошибка Ynison'
    grpc_code = _parse_int(payload.get('grpc_code'))
    http_code = _parse_int(payload.get('http_code'))
    raw_error_code = details.get('ynison-error-code')
    error_code = raw_error_code if isinstance(raw_error_code, str) else None

    error_class: Type[YnisonServerError] = YnisonServerError
    if grpc_code in (_GRPC_UNAUTHENTICATED, _GRPC_PERMISSION_DENIED) or http_code in (401, 403):
        error_class = YnisonUnauthorizedError
    elif error_code == _ERROR_CODE_DEVICE_DISPLACED:
        error_class = YnisonDeviceDisplacedError

    return error_class(
        message=message,
        grpc_code=grpc_code,
        http_code=http_code,
        error_code=error_code,
        backoff_ms=_parse_backoff(details.get('ynison-backoff-millis')),
        go_away_seconds=_parse_int(details.get('ynison-go-away-for-seconds')),
    )


def _make_remote_profile(title: str) -> DeviceProfile:
    return DeviceProfile(title, app_name=messages.DEFAULT_APP_NAME, volume=0.0, volume_steps=0, can_be_player=False)


def _has_source_changed(previous: Optional[Source], current: Optional[Source]) -> bool:
    if previous is None or current is None:
        return False

    return (previous.type, previous.id, previous.filter_id, previous.seeds) != (
        current.type,
        current.id,
        current.filter_id,
        current.seeds,
    )


def _is_replaced(previous: Queue, current: Queue) -> bool:
    if _has_source_changed(previous.source, current.source):
        return True
    if previous.generation == current.generation:
        return False

    known_ids = {(item.type, item.id) for item in previous.items}

    return not any((item.type, item.id) in known_ids for item in current.items)


class _Build(NamedTuple):
    number: int
    queue: Queue
    active_device_id: Optional[str]


class _YnisonClientBase(Generic[ListenerT]):
    """Базовый класс sync- и async-клиентов Ynison. Не предназначен для прямого использования."""

    _BASE_URL = 'wss://ynison.music.yandex.ru'
    _REDIRECT_SERVICE = 'redirector.YnisonRedirectService/GetRedirectToYnison'
    _STATE_SERVICE = V1Adapter.service
    _REDIRECT_TIMEOUT = 10.0
    _READY_TIMEOUT = 5.0

    def __init__(
        self,
        token: str,
        device_id: Optional[str] = None,
        device_title: str = messages.DEFAULT_DEVICE_TITLE,
        max_reconnect_attempts: Optional[int] = None,
        json_backend: Optional[JsonBackend] = None,
        has_queue_provider: bool = False,
        protocol: ProtocolName = 'v1',
        report_unknown_fields: bool = False,
        on_schema_mismatch: Optional[SchemaMismatchHandler] = None,
    ) -> None:
        """Инициализация базового клиента.

        Args:
            token: OAuth-токен Yandex Music.
            device_id: Идентификатор этого клиента в Ynison-сессии. По умолчанию
                детерминированный, вычисленный из токена.
            device_title: Название устройства, которое увидят другие клиенты.
            max_reconnect_attempts: Сколько подряд неудачных переподключений допускается,
                прежде чем :meth:`connect` завершится ошибкой. :obj:`None` означает без ограничения.
                Счётчик сбрасывает первое состояние от сервера, даже если соединение сразу оборвалось.
                Частоту таких подключений сдерживает пауза: она растёт, пока соединение не проработает 30 секунд.
            json_backend: JSON библиотека. По умолчанию используется глобальная.
            has_queue_provider: Умеет ли клиент собирать и продолжать очереди.
            protocol: Версия протокола: `v1`, `v2` или `auto`.
            report_unknown_fields: Сообщать о полях от сервера, которых нет в моделях.
            on_schema_mismatch: Функция, которая получает отчёт вместо записи в лог.

        Raises:
            :class:`ValueError`: Если версия протокола неизвестна.
        """
        self._token = token
        self._device_id = (
            device_id
            if device_id is not None and device_id != ''
            else messages.generate_device_id(seed=f'yandex-music-ynison:{token}')
        )
        self._device_title = device_title
        self._max_reconnect_attempts = max_reconnect_attempts
        self._json_backend = json_backend
        self._report_unknown_fields = report_unknown_fields
        self._on_schema_mismatch = on_schema_mismatch
        self._reported_fields: Set[Tuple[type, FrozenSet[str]]] = set()

        self._redirect_response: Optional[RedirectResponse] = None
        self._latest_state: Optional[ynison_state.PutYnisonStateResponse] = None
        self._state_listeners: List[ListenerT] = []

        self._running = False
        self._attempt_token = token
        self._reconnect = ReconnectPolicy(_DEFAULT_BACKOFF_MS, max_reconnect_attempts)
        self._recorder: Optional[FrameRecorder] = None
        self._build_number = 0
        self._released_build_number = 0
        self._unanswered_count = 0

        self._is_player = False
        self._has_queue_provider = has_queue_provider
        self._profile = _make_remote_profile(device_title)
        self._events = SessionEvents()
        self._calls = CallQueue()
        self._protocol = ProtocolSelector(protocol)
        self._adapter = self._protocol.adapter
        self._has_state = False
        self._is_moving = False
        self._session = self._make_session()

    def _make_session(
        self, handler: Optional[PlayerHandler] = None, settings: Optional[PlayerSettings] = None
    ) -> PlayerSession:
        return PlayerSession(
            self._adapter,
            self._device_id,
            self._profile,
            self._events,
            handler=handler,
            settings=settings,
            has_queue_provider=self._has_queue_provider,
        )

    def _become_player(
        self, profile: DeviceProfile, handler: PlayerHandler, settings: Optional[PlayerSettings]
    ) -> None:
        self._is_player = True
        self._profile = profile
        self._session = self._make_session(handler, settings)

    @property
    def _error_listeners(self) -> List[ErrorListener]:
        return self._events.error.listeners

    @property
    def _last_error(self) -> Optional[YnisonError]:
        return self._reconnect.last_error

    @_last_error.setter
    def _last_error(self, error: Optional[YnisonError]) -> None:
        self._reconnect.last_error = error

    @property
    def _reconnect_attempt(self) -> int:
        return self._reconnect.attempt

    @_reconnect_attempt.setter
    def _reconnect_attempt(self, attempt: int) -> None:
        self._reconnect.attempt = attempt

    @property
    def _backoff_ms(self) -> List[int]:
        return self._reconnect.ladder_ms

    @property
    def latest_state(self) -> Optional[ynison_state.PutYnisonStateResponse]:
        """Последний полученный фрейм состояния или :obj:`None`, если фреймов ещё не было.

        По протоколу v2 всегда :obj:`None`, используйте :attr:`playback_state`.
        """
        return self._latest_state

    @property
    def state(self) -> ynison_state.PutYnisonStateResponse:
        """Последний полученный фрейм состояния.

        Raises:
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если клиент подключён по протоколу v2.
            :class:`yandex_music.exceptions.YnisonError`: Если состояние ещё не получено.
        """
        if self._latest_state is None and not isinstance(self._adapter, V1Adapter):
            raise YnisonUnsupportedError('Ynison v2 не присылает фреймы v1; используйте playback_state')
        if self._latest_state is None:
            raise YnisonError('Состояние ещё не получено; дождитесь первого фрейма от сервера')
        return self._latest_state

    @property
    def json_backend(self) -> JsonBackend:
        """JSON библиотека для фреймов и handshake-заголовков."""
        if self._json_backend is not None:
            return self._json_backend
        return get_default_json_backend()

    @property
    def device_id(self) -> str:
        """Идентификатор этого клиента в Ynison-сессии."""
        return self._device_id

    @property
    def is_running(self) -> bool:
        """Запущен ли цикл подключения (:meth:`connect` или :meth:`session`)."""
        return self._running

    @property
    def current_playable(self) -> Optional[ynison_state.Playable]:
        """Текущий трек очереди из последнего состояния или :obj:`None`."""
        state = self._latest_state
        return utils.get_current_playable(state) if state is not None and bool(state) else None

    @property
    def active_device(self) -> Optional[ynison_state.Device]:
        """Активное устройство из последнего состояния или :obj:`None`."""
        state = self._latest_state
        return utils.get_active_device(state) if state is not None and bool(state) else None

    @property
    def playback_state(self) -> PlaybackState:
        """Состояние воспроизведения, которое не зависит от версии протокола.

        До первого состояния от сервера содержит пустую очередь.
        """
        return self._session.state

    @property
    def connection_state(self) -> ConnectionState:
        """Состояние подключения."""
        return self._session.connection_state

    @property
    def capabilities(self) -> FrozenSet[Capability]:
        """Действия, которые поддерживает протокол подключения."""
        return self._session.capabilities

    def update_token(self, token: str) -> None:
        """Задаёт новый OAuth-токен.

        Текущее соединение не прерывается, токен применяется при следующем подключении.
        Идентификатор устройства не меняется.

        Args:
            token: OAuth-токен Yandex Music.
        """
        self._token = token

    def record_frames(self, recorder: Optional[FrameRecorder]) -> None:
        """Включает запись фреймов для тестов и отладки.

        Если записать фрейм не удалось, запись выключается, а ошибка один раз приходит в :meth:`on_error`.
        Соединение при этом не рвётся.

        Args:
            recorder: Рекордер, который обезличивает фреймы. :obj:`None` выключает запись.
        """
        self._recorder = recorder

    def on_playback(self, listener: PlaybackListenerT) -> PlaybackListenerT:
        """Регистрирует слушателя воспроизведения: трек, пауза, перемотка, скорость, очередь.

        Обычный ход времени события не вызывает: текущую позицию возвращает
        :meth:`yandex_music.ynison.playback.PlaybackStatus.get_position_ms`.

        Args:
            listener: Callable, принимающий :class:`yandex_music.ynison.playback.PlaybackState`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._add_listener(self._events.playback, listener)
        return listener

    def on_queue(self, listener: QueueListenerT) -> QueueListenerT:
        """Регистрирует слушателя очереди: состав, текущий элемент, повтор и перемешивание.

        Args:
            listener: Callable, принимающий :class:`yandex_music.ynison.playback.Queue`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._add_listener(self._events.queue, listener)
        return listener

    def on_devices(self, listener: DevicesListenerT) -> DevicesListenerT:
        """Регистрирует слушателя списка устройств.

        Args:
            listener: Callable, принимающий :obj:`tuple` из :class:`yandex_music.ynison.playback.PlaybackDevice`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._add_listener(self._events.devices, listener)
        return listener

    def on_active_device(self, listener: ActiveDeviceListenerT) -> ActiveDeviceListenerT:
        """Регистрирует слушателя активного устройства.

        Args:
            listener: Callable, принимающий :class:`yandex_music.ynison.playback.PlaybackDevice`
                или :obj:`None`, если активного устройства нет.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._add_listener(self._events.active_device, listener)
        return listener

    def on_connection(self, listener: ConnectionListenerT) -> ConnectionListenerT:
        """Регистрирует слушателя состояния подключения.

        Args:
            listener: Callable, принимающий :class:`yandex_music.ynison.playback.ConnectionState`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._add_listener(self._events.connection, listener)
        return listener

    def on_state(self, listener: ListenerT) -> ListenerT:
        """Регистрирует listener, вызываемый на каждый фрейм состояния.

        Можно использовать как декоратор. Исключения listener'а логируются
        в логгер `yandex_music.ynison` и не прерывают приём фреймов.
        По протоколу v2 не вызывается, используйте :meth:`on_playback`.

        Args:
            listener: Callable, принимающий
                :class:`yandex_music.ynison.models.ynison_state.PutYnisonStateResponse`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._state_listeners.append(listener)
        return listener

    def on_error(self, listener: ErrorListener) -> ErrorListener:
        """Регистрирует listener нетерминальных ошибок.

        Вызывается на ошибки, после которых клиент продолжает работу: отклонённый
        сервером запрос (:class:`yandex_music.exceptions.YnisonServerError`) и потерю
        соединения перед переподключением (:class:`yandex_music.exceptions.YnisonConnectionClosedError`).
        Сюда же приходит ошибка записи фреймов, если рекордер отключился.

        Если волну не удалось продолжить из-за сети, приходит отдельная ошибка на каждую попытку. Запрос
        повторяется через 1, 2, 4, 8, 16 и дальше каждые 30 секунд: пока играет трек и ещё до пяти минут после
        остановки из-за нехватки треков. За эти пять минут может прийти до 14 ошибок подряд.

        Терминальные ошибки выбрасываются из :meth:`connect`.

        Args:
            listener: Callable, принимающий :class:`yandex_music.exceptions.YnisonError`.

        Returns:
            Тот же listener (для удобства использования как декоратор).
        """
        self._error_listeners.append(listener)
        return listener

    def remove_listener(self, listener: Callable[..., object]) -> None:
        """Удаляет listener, зарегистрированный через любой метод `on_*`.

        Если listener не зарегистрирован, вызов игнорируется.
        """
        self._state_listeners = [item for item in self._state_listeners if item != listener]
        self._events.remove(listener)

    def _add_listener(self, registry: ListenerRegistry[PayloadT], listener: Callable[[PayloadT], object]) -> None:
        registry.listeners.append(listener)

    def _get_device_info(self, redirect: Optional[RedirectResponse]) -> str:
        device_info = {
            'Ynison-Device-Id': self._device_id,
            # да, они реально тут хотят вложенный json.dumps иначе не работает
            'Ynison-Device-Info': self.json_backend.dumps(self._get_app_info()),
        }
        if redirect is not None:
            device_info['Ynison-Redirect-Ticket'] = redirect.redirect_ticket
            device_info['Ynison-Session-Id'] = str(redirect.session_id)
        return self.json_backend.dumps(device_info)

    def _get_app_info(self) -> Dict[str, str]:
        device_type = str(int(self._profile.type))
        if not self._is_player:
            return {'app_name': self._device_title, 'type': device_type}

        return {
            'app_name': self._profile.app_name,
            'app_version': self._profile.app_version,
            'type': device_type,
        }

    def _get_subprotocols(self, redirect: Optional[RedirectResponse] = None) -> List[str]:
        return ['Bearer', 'v2', urllib.parse.quote(self._get_device_info(redirect))]

    def _get_headers(self) -> Dict[str, str]:
        return {
            'Origin': 'https://music.yandex.ru',  # важно
            'Authorization': f'OAuth {self._token}',  # ещё важнее
        }

    def _redirect_uri(self) -> str:
        return f'{self._BASE_URL}/{self._REDIRECT_SERVICE}'

    def _state_uri(self, redirect: RedirectResponse) -> str:
        return f'wss://{redirect.host}/{self._adapter.service}'

    def _ping_params(self, redirect: RedirectResponse) -> Tuple[float, float]:
        params = redirect.keep_alive_params
        interval = float(params.keep_alive_time_seconds) if bool(params) else 0.0
        timeout = float(params.keep_alive_timeout_seconds) if bool(params) else 0.0
        return (
            interval if interval != 0 else _DEFAULT_PING_INTERVAL,
            timeout if timeout != 0 else _DEFAULT_PING_TIMEOUT,
        )

    def _full_state_request(self) -> ynison_state.PutYnisonStateRequest:
        return messages.build_full_state_request(self._device_id, title=self._device_title)

    def _dump_request(self, request: ynison_state.PutYnisonStateRequest) -> str:
        if not isinstance(self._adapter, V1Adapter):
            raise YnisonUnsupportedError('Запрос v1 нельзя отправить по протоколу v2')

        return self._dump_payload(request.to_dict())

    def _dump_payload(self, payload: Payload) -> str:
        frame = self.json_backend.dumps(payload)
        if self._recorder is not None:
            self._record(self._recorder.record_request, frame)

        return frame

    def _record(self, record: Callable[[str], None], frame: str) -> None:
        try:
            record(frame)
        except (OSError, RuntimeError, TypeError, ValueError) as e:
            self._recorder = None
            logger.warning('Ynison: запись фреймов выключена: %r', e)
            failure = YnisonError(f'Запись фреймов выключена из-за ошибки: {type(e).__name__}')
            failure.__cause__ = e
            self._schedule(self._session.emit_error(failure).calls)

    def _schedule(self, calls: Sequence[Call]) -> None:
        raise NotImplementedError

    def _load_frame(self, message: str) -> Dict[str, object]:
        data: object = None
        problem: Optional[str] = None
        try:
            data = self.json_backend.loads(message)
        except ValueError as e:
            problem = type(e).__name__
        if problem is not None:
            raise YnisonError(f'Некорректный фрейм от сервера: {problem}')
        if not isinstance(data, dict):
            raise YnisonError(f'Некорректный фрейм от сервера: ожидался объект, получено {type(data).__name__}')
        error = data.get('error')
        if isinstance(error, dict):
            raise self._make_server_error(error)
        return data

    def _make_server_error(self, payload: Dict[str, object]) -> YnisonError:
        error = parse_server_error(payload)
        self._is_moving = self._is_rebalance(error)
        fallback = parse_fallback(payload) if self._protocol.is_v2 else None
        if fallback is None:
            return error

        fallback.__cause__ = error
        return fallback

    @contextmanager
    def _watch_unknown_fields(self, service: str) -> Generator[None, None, None]:
        if not self._report_unknown_fields:
            yield
            return

        with collect_unknown_fields() as found:
            try:
                yield
            finally:
                new_keys = found.keys() - self._reported_fields
                self._reported_fields.update(new_keys)
                self._schedule([self._make_report(model, found[model, names], service) for model, names in new_keys])

    def _make_report(self, model: type, values: Mapping[str, object], service: str) -> Call:
        shapes = hide_values(values)

        def report() -> None:
            try:
                report_schema_mismatch(
                    model,
                    None,
                    unknown_fields=shapes,
                    unknown_values=shapes,
                    endpoint=f'WebSocket /{service}',
                    handler=self._on_schema_mismatch,
                )
            except Exception:
                logger.exception('Ynison: обработчик отчёта о неизвестных полях завершился ошибкой')

        return Call(CallKind.EVENT, report)

    def _parse_message(self, message: MessageT, data: Dict[str, object]) -> MessageT:
        try:
            return message.from_dict(data)
        except (AttributeError, KeyError, OverflowError, TypeError, ValueError) as e:
            failure = make_parse_error(type(message), e)

        raise failure

    def _parse_redirect_frame(self, message: str) -> RedirectResponse:
        data = self._load_frame(message)
        with self._watch_unknown_fields(self._REDIRECT_SERVICE):
            response = self._parse_message(RedirectResponse(), data)
        required = {
            'redirect_ticket': response.redirect_ticket,
            'session_id': response.session_id,
            'host': response.host,
        }
        missing = [name for name, value in required.items() if value in ('', 0)]
        if len(missing) > 0:
            raise YnisonError(f'Неполный ответ сервиса редиректа, не заполнено: {", ".join(missing)}')
        self._redirect_response = response
        return response

    def _parse_state_frame(self, message: str) -> ynison_state.PutYnisonStateResponse:
        _ = self._decode_frame(message)
        return self.state

    def _decode_frame(self, message: str) -> ServerUpdate:
        if self._recorder is not None:
            self._record(self._recorder.record_response, message)

        data = self._load_frame(message)
        with self._watch_unknown_fields(self._adapter.service):
            update = self._adapter.decode(data, messages.get_timestamp())
        if isinstance(update.message, ynison_state.PutYnisonStateResponse):
            self._latest_state = update.message
        self._has_state = True
        self._is_moving = False
        self._reconnect.mark_healthy()

        return update

    def _remember_error(self, error: YnisonError) -> None:
        self._reconnect.remember_error(error)

    def _prepare_attempt(self) -> None:
        self._attempt_token = self._token
        self._unanswered_count = 0

    def _is_terminal(self, error: YnisonError) -> bool:
        if isinstance(error, YnisonUnauthorizedError):
            return self._attempt_token == self._token
        if isinstance(error, YnisonProtocolError):
            return not self._can_fall_back(error)
        if self._is_player:
            return isinstance(error, YnisonDeviceDisplacedError)

        return is_terminal_error(error)

    def _ends_connection(self, error: YnisonError) -> bool:
        return is_terminal_error(error) or self._is_rebalance(error) or isinstance(error, YnisonProtocolError)

    def _is_rebalance(self, error: YnisonError) -> bool:
        return self._max_reconnect_attempts != 0 and is_rebalance_error(error)

    def _can_fall_back(self, error: YnisonError) -> bool:
        return (
            isinstance(error, ProtocolFallbackError)
            and self._protocol.can_fall_back
            and supports_connection(V1Adapter(), self._profile)
        )

    def _fall_back(self, error: YnisonError) -> bool:
        if not isinstance(error, ProtocolFallbackError) or not self._can_fall_back(error):
            return False

        logger.info('Ynison: переход на протокол v1 по требованию сервера: %s', error)
        self._adapter = self._protocol.fall_back()
        self._session.replace_adapter(self._adapter, error.rid)

        return True

    def _restore_protocol(self) -> None:
        adapter = self._protocol.reset()
        if adapter is not self._adapter:
            self._adapter = adapter
            self._session.replace_adapter(adapter)

    def _is_resumable(self) -> bool:
        return not isinstance(self._last_error, YnisonDeviceDisplacedError)

    def _to_reconnectable_error(self, exc: BaseException) -> YnisonError:
        """Классифицирует исключение receive-loop'а.

        Returns:
            :class:`yandex_music.exceptions.YnisonError`: Ошибка, после которой нужно переподключиться.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если ошибка терминальная.
        """
        if isinstance(exc, YnisonError):
            if self._is_terminal(exc):
                self._last_error = exc
                raise exc
            return exc
        if _transport.is_auth_failure(exc):
            unauthorized = YnisonUnauthorizedError('Сервер Ynison отклонил токен', http_code=401)
            unauthorized.__cause__ = exc
            return self._to_reconnectable_error(unauthorized)

        error = self._make_loss_error(f'Соединение с Ynison потеряно: {exc!r}')
        error.__cause__ = exc
        return error

    def _make_loss_error(self, text: str) -> YnisonConnectionClosedError:
        if self._unanswered_count > 0:
            text = f'{text}, команд без ответа: {self._unanswered_count}'

        return YnisonConnectionClosedError(text)

    def _next_reconnect_delay(self) -> float:
        """Увеличивает счётчик попыток и возвращает задержку перед следующей, в секундах.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Последняя ошибка, если превышен лимит попыток.
        """
        jitter_ms = random.uniform(0, 250)  # noqa: S311
        return self._reconnect.next_delay(jitter_ms)

    def _reset_connection_state(self) -> None:
        self._redirect_response = None
        self._latest_state = None
        self._has_state = False
        self._reconnect = ReconnectPolicy(_DEFAULT_BACKOFF_MS, self._max_reconnect_attempts)
        self._restore_protocol()

    def _no_connection_error(self) -> YnisonConnectionClosedError:
        error = YnisonConnectionClosedError('Нет активного соединения с Ynison; вызовите connect() или session()')
        if self._last_error is not None and is_terminal_error(self._last_error):
            error = YnisonConnectionClosedError(f'Соединение с Ynison завершено: {self._last_error}')
            error.__cause__ = self._last_error
        return error

    def _uses_legacy_commands(self) -> bool:
        return not self._is_player and not self._adapter.forwards_commands and not self._is_rebalancing()

    def _is_rebalancing(self) -> bool:
        return self._is_moving and self.is_running and not self._session.is_ready

    def _build_legacy_request(self, command: Command) -> Optional[ynison_state.PutYnisonStateRequest]:
        if not self._uses_legacy_commands() or self._session.has_pending_edits():
            return None

        if isinstance(command, (PlayCommand, PauseCommand)):
            return self._build_set_paused_request(paused=isinstance(command, PauseCommand))
        if isinstance(command, NextTrackCommand):
            return self._build_change_track_request(delta=1)
        if isinstance(command, PreviousTrackCommand) and command.force:
            return self._build_change_track_request(delta=-1)

        return None

    def _mirror_request(self, command: Command, request: ynison_state.PutYnisonStateRequest) -> SessionOutput:
        if isinstance(command, (PlayCommand, PauseCommand)):
            return self._session.mirror(
                command, decode_version(request.update_playing_status.playing_status.version), rid=request.rid
            )

        player_state = request.update_player_state.player_state

        return self._session.mirror(
            command,
            decode_version(player_state.status.version),
            decode_version(player_state.player_queue.version),
            rid=request.rid,
        )

    def _open_build(self) -> _Build:
        self._build_number += 1
        state = self._session.state

        active_device_id = state.active_device_id if not self._session.is_releasing else None

        return _Build(self._build_number, state.queue, active_device_id)

    def _can_cancel_build(self) -> bool:
        return self._session.can_release or not self._is_foreign_device(self._session.state.active_device_id)

    def _cancel_build(self) -> None:
        self._released_build_number = self._build_number

    def _is_build_cancelled(self, build: _Build) -> bool:
        return build.number <= self._released_build_number

    def _check_build(self, build: _Build) -> None:
        state = self._session.state
        if build.number != self._build_number:
            raise YnisonConflictError('Запуск отменён: после него запущена другая очередь')
        if state.active_device_id not in (build.active_device_id, self._device_id):
            raise YnisonConflictError('Запуск отменён: пока собиралась очередь, сменилось активное устройство')
        is_own = state.queue.generation == self._session.takeover_generation
        if not is_own and _is_replaced(build.queue, state.queue):
            raise YnisonConflictError('Запуск отменён: пока собиралась очередь, её заменило другое устройство')

    def _execute_built(self, build: _Build, command: PlayQueueCommand) -> SessionOutput:
        if self._is_build_cancelled(build):
            return SessionOutput()

        self._check_build(build)

        return self._session.execute(command)

    def _make_send_error(self, call: Call, error: Exception) -> YnisonError:
        failure = YnisonError(f'Не удалось сообщить серверу о вызове {call.kind.value}: {type(error).__name__}')
        failure.__cause__ = error

        return failure

    def _make_start_command(self, source: Source, options: Optional[StartOptions]) -> StartCommand:
        return StartCommand(source, options if options is not None else StartOptions())

    def _make_play_command(self, command: StartCommand, queue: Queue) -> PlayQueueCommand:
        options = command.options
        if options.repeat_mode is not RepeatMode.NONE:
            queue = replace(queue, repeat_mode=options.repeat_mode)

        return PlayQueueCommand(
            replace(queue, is_start_replaced=False),
            position_ms=options.position_ms if not queue.is_start_replaced else 0,
            shuffle=options.shuffle and queue.shuffle is None,
        )

    def _not_ready_error(self) -> YnisonConnectionClosedError:
        error = YnisonConnectionClosedError(f'Соединение с Ynison не восстановилось за {self._READY_TIMEOUT} с')
        error.__cause__ = self._last_error

        return error

    def _can_execute(self, must_be_online: bool = False) -> bool:
        return self._session.is_ready or (self._session.is_active and not must_be_online)

    def _interrupted_error(self) -> YnisonConnectionClosedError:
        error = YnisonConnectionClosedError('Соединение с Ynison потеряно, команда не выполнена')
        error.__cause__ = self._last_error

        return error

    def _is_foreign_device(self, device_id: Optional[str]) -> bool:
        return device_id is not None and device_id != self._device_id

    def _build_set_paused_request(self, paused: bool) -> ynison_state.PutYnisonStateRequest:
        state = self.state
        if utils.get_active_device(state) is None:
            raise YnisonNoActiveDeviceError('Нет активного устройства, на котором можно поставить паузу/продолжить')
        return messages.build_set_paused_request(self._device_id, state.player_state.status, paused=paused)

    def _build_change_track_request(self, delta: int) -> ynison_state.PutYnisonStateRequest:
        return messages.build_change_track_request(self._device_id, self.state.player_state, delta=delta)

    def _build_set_volume_request(
        self, volume: float, target_device_id: Optional[str]
    ) -> ynison_state.PutYnisonStateRequest:
        target = target_device_id
        if target is None:
            active = utils.get_active_device(self.state)
            target = active.info.device_id if active is not None else None
        if target is None or target in {'', self._device_id}:
            raise YnisonNoActiveDeviceError(
                'Нет активного устройства для изменения громкости; укажите target_device_id явно'
            )
        return messages.build_set_volume_request(self._device_id, target, volume)
