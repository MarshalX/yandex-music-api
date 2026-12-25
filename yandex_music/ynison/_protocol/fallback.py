"""Отказ сервера от второй версии протокола.

Сервер требует первую версию, когда активное устройство работает по ней.
"""

from typing import Dict, Optional

from yandex_music.exceptions import YnisonProtocolError
from yandex_music.ynison._protocol.json_object import is_object

_GRPC_FAILED_PRECONDITION = '9'
_ERROR_CODE_FALLBACK_REQUIRED = '400090004'
_ERROR_CODE_PROTOCOL_UNSUPPORTED = '400090005'
_FALLBACK_DETAILS = {
    'contract_code': 'CONTRACT_V1_FALLBACK_REQUIRED',
    'reason': 'ACTIVE_DEVICE_USES_V1',
    'command_applied': 'false',
}


class ProtocolFallbackError(YnisonProtocolError):
    """Класс исключения, вызываемого, когда сервер просит перейти на первую версию протокола.

    Attributes:
        rid (:obj:`str`): Идентификатор запроса, который сервер не применил. Пустая строка, если неизвестен.
    """

    def __init__(self, message: str, rid: str = '') -> None:
        super().__init__(message)
        self.rid = rid


def parse_fallback(payload: Dict[str, object]) -> Optional[ProtocolFallbackError]:
    """Проверяет, что сервер просит перейти на первую версию протокола.

    Args:
        payload: Содержимое ключа `error` из JSON-фрейма.

    Returns:
        :class:`ProtocolFallbackError` | :obj:`None`: Исключение (не выброшенное) или :obj:`None`,
            если ошибка о другом.
    """
    if _get_text(payload, 'grpc_code') != _GRPC_FAILED_PRECONDITION:
        return None

    details = {**_get_details(payload, 'extra_headers'), **_get_details(payload, 'details')}
    error_code = details.get('ynison-error-code', '')
    message = f'Сервер не поддерживает Ynison v2: {_get_text(payload, "message")} ({error_code})'

    if error_code == _ERROR_CODE_PROTOCOL_UNSUPPORTED:
        return ProtocolFallbackError(message)

    rid = details.get('rid', '')
    is_confirmed = all(details.get(name, '').lower() == value.lower() for name, value in _FALLBACK_DETAILS.items())

    if error_code == _ERROR_CODE_FALLBACK_REQUIRED and is_confirmed and rid != '':
        return ProtocolFallbackError(message, rid)

    return None


def _get_text(payload: Dict[str, object], name: str) -> str:
    value = payload.get(name)

    return str(value) if value is not None else ''


def _get_details(payload: Dict[str, object], name: str) -> Dict[str, str]:
    details = payload.get(name)

    return {key.lower(): str(value) for key, value in details.items()} if is_object(details) else {}
