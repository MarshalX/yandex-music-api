"""Тонкая обёртка над websockets для Ynison.

Используются реализации `websockets.sync` и `websockets.asyncio` (websockets >= 13.1).
Логика переподключения живёт в клиентах, а не здесь.
"""

import inspect
import logging
import re
import threading
import time
from typing import TYPE_CHECKING, Dict, List, Optional, Union

from typing_extensions import override
from websockets.asyncio.client import ClientConnection as AsyncClientConnection
from websockets.asyncio.client import connect as _async_connect
from websockets.exceptions import ConnectionClosed, InvalidHandshake, InvalidStatus, WebSocketException
from websockets.frames import Opcode
from websockets.protocol import State
from websockets.sync.client import ClientConnection as SyncConnection
from websockets.sync.client import connect as _sync_connect
from websockets.typing import Subprotocol
from websockets.version import version as _websockets_version

if TYPE_CHECKING:
    from websockets.legacy.client import WebSocketClientProtocol

# asyncio-реализация websockets 13.x на Python 3.8 теряет фрейм, пришедший сразу после handshake,
# а сервис редиректа Ynison отвечает именно так. Legacy-реализация в 13.x работает корректно
# и ещё не помечена устаревшей. websockets >= 14 на Python 3.8 не устанавливается.
_WEBSOCKETS_ASYNCIO_MIN_MAJOR = 14
USE_LEGACY_ASYNC = int(_websockets_version.split('.')[0]) < _WEBSOCKETS_ASYNCIO_MIN_MAJOR
if USE_LEGACY_ASYNC:
    from websockets.legacy.client import connect as _legacy_async_connect

AsyncConnection = Union[AsyncClientConnection, 'WebSocketClientProtocol']

__all__ = [
    'AsyncConnection',
    'ConnectionClosed',
    'SyncConnection',
    'WebSocketException',
    'is_auth_failure',
    'open_async',
    'open_sync',
    'start_sync_keepalive',
]

_OPEN_TIMEOUT = 10.0
_CLOSE_TIMEOUT = 0.1
# Состояние с длинной очередью легко превышает дефолтный 1 МиБ websockets.
_MAX_FRAME_SIZE = 64 * 1024 * 1024
_HIDDEN = '<скрыто>'
_SECRET_HEADER = re.compile(r'(authorization|sec-websocket-protocol)(\W+).*', re.IGNORECASE | re.DOTALL)
_SECRET_NAME = b'ticket'

# Встроенный keepalive у sync-клиента появился в websockets 15.0.
SYNC_KEEPALIVE_SUPPORTED = 'ping_interval' in inspect.signature(_sync_connect).parameters


class _SecretFilter(logging.Filter):
    """Скрывает токен и ticket редиректора в отладочном журнале websockets."""

    @override
    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = _describe_record(record)
        record.args = None

        return True


def _describe_record(record: logging.LogRecord) -> str:
    values = record.args if isinstance(record.args, tuple) else ()
    if any(_has_secret(value) for value in values):
        return f'{str(record.msg)[:1]} {_HIDDEN}'

    return _SECRET_HEADER.sub(rf'\1\2{_HIDDEN}', record.getMessage())


def _has_secret(value: object) -> bool:
    data: object = getattr(value, 'data', None)
    if not isinstance(data, (bytes, bytearray, memoryview)):
        return False

    return getattr(value, 'opcode', None) == Opcode.CONT or _SECRET_NAME in bytes(data).lower()


def _make_logger() -> logging.Logger:
    result = logging.getLogger('websockets.client.ynison')
    result.addFilter(_SecretFilter())

    return result


_logger = _make_logger()


def is_auth_failure(exc: BaseException) -> bool:
    """Проверяет, что handshake отклонён из-за аутентификации (HTTP 401/403)."""
    if isinstance(exc, InvalidStatus):
        return exc.response.status_code in (401, 403)
    # legacy InvalidStatusCode
    return isinstance(exc, InvalidHandshake) and getattr(exc, 'status_code', None) in (401, 403)


def open_sync(
    uri: str,
    headers: Dict[str, str],
    subprotocols: List[str],
    ping_interval: Optional[float] = None,
    ping_timeout: Optional[float] = None,
) -> SyncConnection:
    """Открывает синхронное websocket-соединение."""
    protocols = [Subprotocol(item) for item in subprotocols]
    if SYNC_KEEPALIVE_SUPPORTED:
        manager = _sync_connect(
            uri,
            additional_headers=headers,
            subprotocols=protocols,
            open_timeout=_OPEN_TIMEOUT,
            close_timeout=_CLOSE_TIMEOUT,
            max_size=_MAX_FRAME_SIZE,
            logger=_logger,
            ping_interval=ping_interval,
            ping_timeout=ping_timeout,
        )
    else:
        manager = _sync_connect(
            uri,
            additional_headers=headers,
            subprotocols=protocols,
            open_timeout=_OPEN_TIMEOUT,
            close_timeout=_CLOSE_TIMEOUT,
            max_size=_MAX_FRAME_SIZE,
            logger=_logger,
        )
    # websockets >= 17.1 без контекстного менеджера выдаёт DeprecationWarning.
    # Закрытие остаётся за клиентом через close(); __enter__ возвращает само соединение.
    _ = manager.__enter__()
    return manager


async def open_async(
    uri: str,
    headers: Dict[str, str],
    subprotocols: List[str],
    ping_interval: Optional[float] = None,
    ping_timeout: Optional[float] = None,
) -> AsyncConnection:
    """Открывает асинхронное websocket-соединение."""
    protocols = [Subprotocol(item) for item in subprotocols]
    if USE_LEGACY_ASYNC:
        return await _legacy_async_connect(
            uri,
            extra_headers=headers,
            subprotocols=protocols,
            open_timeout=_OPEN_TIMEOUT,
            close_timeout=_CLOSE_TIMEOUT,
            max_size=_MAX_FRAME_SIZE,
            logger=_logger,
            ping_interval=ping_interval,
            ping_timeout=ping_timeout,
        )

    return await _async_connect(
        uri,
        additional_headers=headers,
        subprotocols=protocols,
        open_timeout=_OPEN_TIMEOUT,
        close_timeout=_CLOSE_TIMEOUT,
        max_size=_MAX_FRAME_SIZE,
        logger=_logger,
        ping_interval=ping_interval,
        ping_timeout=ping_timeout,
    )


def start_sync_keepalive(connection: SyncConnection, interval: float, timeout: float) -> None:
    """Запускает ping-поток для sync-соединения, если websockets не умеет это сам (< 15.0).

    Поток завершается вместе с соединением. Если pong не пришёл за `timeout`,
    соединение закрывается, и receive-loop клиента уйдёт на переподключение.
    """
    if SYNC_KEEPALIVE_SUPPORTED or interval == 0:
        return

    def worker() -> None:
        while connection.protocol.state is not State.CLOSED:
            try:
                pong = connection.ping()
            except (ConnectionClosed, RuntimeError):
                return
            if not pong.wait(timeout):
                connection.close()
                return
            time.sleep(interval)

    threading.Thread(target=worker, name='ynison-keepalive', daemon=True).start()
