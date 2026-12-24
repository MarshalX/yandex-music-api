"""Сбор полей входящих сообщений, которые неизвестны библиотеке."""

import re
from contextlib import contextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING, Dict, FrozenSet, Generator, Mapping, Optional, Tuple

from yandex_music.utils.normalize import _normalize_key
from yandex_music.ynison._protocol.json_object import is_array, is_object

if TYPE_CHECKING:
    from yandex_music import JSONType

_MAX_DEPTH = 5
_ID_KEY = '{id}'
_EMPTY_VALUES: 'Mapping[type, JSONType]' = {bool: False, int: 0, float: 0.0, str: ''}
_FIELD_NAME = re.compile(r'^(?!(?:\D*\d){3})[a-z][A-Za-z\d_]{0,63}$')
_HEX_ID = re.compile(r'^(?=.*\d)[\da-f]{8,}$')

UnknownFields = Dict[Tuple[type, FrozenSet[str]], Mapping[str, object]]
"""Неизвестные поля со значениями. Ключ состоит из класса сообщения и имён полей."""

_found: ContextVar[Optional[UnknownFields]] = ContextVar('yandex_music_ynison_unknown_fields', default=None)


@contextmanager
def collect_unknown_fields() -> Generator[UnknownFields, None, None]:
    """Собирает неизвестные поля всех сообщений, разобранных внутри блока, включая вложенные.

    Yields:
        :obj:`dict`: Найденные поля. Одинаковые наборы полей одного класса не повторяются.
    """
    found: UnknownFields = {}
    token = _found.set(found)
    try:
        yield found
    finally:
        _found.reset(token)


def remember_unknown_fields(model: type, values: Mapping[str, object]) -> None:
    """Запоминает неизвестные поля сообщения. Вне :func:`collect_unknown_fields` ничего не делает.

    Args:
        model: Класс сообщения.
        values: Неизвестные поля и их значения.
    """
    found = _found.get()
    if found is not None and len(values) > 0:
        _ = found.setdefault((model, frozenset(values)), values)


def hide_values(values: Mapping[str, object]) -> 'Dict[str, JSONType]':
    """Оставляет от неизвестных полей только имена и типы.

    Ключи, непохожие на имена полей, заменяются: в словаре по устройствам или трекам это идентификаторы.

    Args:
        values: Неизвестные поля и их значения.

    Returns:
        :obj:`dict`: Поля в snake_case с пустыми значениями тех же типов.
    """
    return {
        _normalize_key(name) if _is_field_name(name) else _ID_KEY: _hide(value, depth=0)
        for name, value in values.items()
    }


def _hide(value: object, depth: int) -> 'JSONType':
    if is_object(value):
        return _hide_object(value, depth) if depth < _MAX_DEPTH else {}

    if is_array(value):
        if depth < _MAX_DEPTH:
            return [_hide(item, depth + 1) for item in value]

        return [None] if len(value) > 0 else []

    return _EMPTY_VALUES.get(type(value))


def _hide_object(value: Mapping[str, object], depth: int) -> 'Dict[str, JSONType]':
    return {
        key if _is_field_name(key) else str(index): _hide(item, depth + 1)
        for index, (key, item) in enumerate(value.items())
    }


def _is_field_name(key: str) -> bool:
    return _FIELD_NAME.match(key) is not None and _HEX_ID.match(key) is None
