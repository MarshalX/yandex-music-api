"""Значения-заглушки для аргументов методов.

Каждая заглушка уникальна, поэтому по значению в запросе видно, из какого аргумента
оно получено и какого типа. Модели создаются настоящими, со всеми заполненными полями.
"""

import dataclasses
import json
import re
import typing
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from openapi_generator.annotations import NONE_TYPE, SEQUENCES, is_model, model_fields, type_hints
from yandex_music import YandexMusicModel

_STRING_FORMAT = 'arg{:04d}z'
_NUMBER_BASE = 900_000_000
_TOKEN = re.compile(r'arg\d{4}z|(?<![\d.])9\d{8}(?:\.5)?(?![\d.])')


@dataclasses.dataclass(frozen=True)
class Placeholder:
    """Сведения о заглушке: имя аргумента и тип значения."""

    argument: str
    type: Any


def without_nulls(value: Any) -> Any:
    """Копия JSON-значения без полей, равных None."""
    if isinstance(value, dict):
        return {key: without_nulls(item) for key, item in value.items() if item is not None}
    if isinstance(value, list):
        return [without_nulls(item) for item in value]
    return value


def zip_longest(options: List[List[Any]]) -> List[List[Any]]:
    """Наборы из i-х вариантов каждого списка. У коротких списков повторяется последний вариант."""
    count = max((len(items) for items in options), default=1)
    return [[items[min(index, len(items) - 1)] for items in options] for index in range(count)]


def alternatives(type_: Any, *, nested: bool = False) -> List[Any]:
    """Варианты аннотации без Union: `Union[str, List[int]]` даёт `List[int]` и `str`.

    None учитывается только внутри коллекций: отсутствие аргумента проверяется отдельно.
    """
    origin: Any = typing.get_origin(type_)
    args = typing.get_args(type_)
    if origin is typing.Union:
        if bytes in args:
            return [bytes]
        options = [option for arg in args if arg is not NONE_TYPE for option in alternatives(arg, nested=nested)]
        options.sort(key=lambda option: typing.get_origin(option) not in SEQUENCES)
        return [*options, NONE_TYPE] if nested and NONE_TYPE in args else options
    if origin in SEQUENCES and origin is not tuple:
        return [List[option] for option in alternatives(args[0], nested=True)]
    if origin is tuple:
        generic: Any = Tuple
        return [generic[tuple(items)] for items in zip_longest([alternatives(arg) for arg in args])]
    if origin is dict:
        return [Dict[args[0], option] for option in alternatives(args[1], nested=True)]
    return [type_]


class Placeholders:
    """Создание заглушек и поиск их в запросах."""

    def __init__(self) -> None:
        """Создаёт пустой реестр."""
        self._known: Dict[str, Placeholder] = {}
        self._models: Dict[str, type] = {}
        self._stack: List[type] = []

    def create(self, type_: Any, argument: str) -> Any:
        """Заглушка, повторяющая форму аннотации."""
        origin: Any = typing.get_origin(type_)
        args = typing.get_args(type_)
        if type_ is NONE_TYPE:
            return None
        if origin is typing.Union:
            return self.create(alternatives(type_)[0], argument)
        if origin is tuple:
            return tuple(self.create(arg, argument) for arg in args)
        if origin in SEQUENCES:
            return [self.create(args[0], argument) for _ in range(2)]
        if origin is dict:
            key_type: Any = args[0]
            is_enum = isinstance(key_type, type) and issubclass(key_type, Enum)
            keys: List[Any] = [*key_type] if is_enum else [self.create(key_type, argument)]
            return {key: self.create(args[1], argument) for key in keys}
        if is_model(type_):
            return self._create_model(type_, argument)
        if type_ is bool:
            return True
        if type_ is bytes:
            return b'\x00'
        return self._create_scalar(type_, argument)

    def _create_scalar(self, type_: Any, argument: str) -> Any:
        number = len(self._known)
        value: Any = _STRING_FORMAT.format(number)
        if type_ in {int, float}:
            value = _NUMBER_BASE + number + (0.5 if type_ is float else 0)
        self._known[str(value)] = Placeholder(argument, type_)
        return value

    def _create_model(self, cls: Any, argument: str) -> Optional[YandexMusicModel]:
        """Модель со всеми полями. Вложенная в саму себя модель заменяется на None."""
        if cls in self._stack:
            return None

        self._stack.append(cls)
        hints = type_hints(cls)
        values = {field.name: self.create(hints[field.name], argument) for field in model_fields(cls)}
        instance: YandexMusicModel = cls(**values)
        _ = self._stack.pop()

        self._models[self._fingerprint(instance.to_dict(for_request=True))] = cls
        return instance

    @staticmethod
    def _fingerprint(value: Any) -> str:
        """Содержимое словаря в виде, который не зависит от порядка ключей и пустых полей."""
        return json.dumps(without_nulls(value), sort_keys=True, default=str)

    def find(self, value: Any) -> Optional[Placeholder]:
        """Заглушка, которой равно значение целиком."""
        return self._known.get(str(value))

    def split(self, text: str) -> List[Tuple[str, Optional[Placeholder]]]:
        """Разбиение строки на обычный текст и заглушки."""
        parts: List[Tuple[str, Optional[Placeholder]]] = []
        position = 0
        for match in _TOKEN.finditer(text):
            placeholder = self._known.get(match.group())
            if placeholder is None:
                continue
            parts.extend([(text[position : match.start()], None), (match.group(), placeholder)])
            position = match.end()
        return [part for part in [*parts, (text[position:], None)] if part[0] != '']

    def find_model(self, value: Dict[str, Any]) -> Optional[Tuple[type, List[str]]]:
        """Модель, из которой получен словарь, и ключи, добавленные к её полям."""
        fingerprint = self._fingerprint(value)
        if fingerprint in self._models:
            return self._models[fingerprint], []

        for known, cls in self._models.items():
            fields: Dict[str, Any] = json.loads(known)
            if len(fields) > 0 and all(value.get(key) == item for key, item in fields.items()):
                return cls, [key for key in value if key not in fields]
        return None
