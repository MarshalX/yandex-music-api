"""JSON Schema по аннотациям типов и моделям библиотеки."""

import collections.abc
import dataclasses
import os
import sys
import typing
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

import yandex_music
from openapi_generator import docstrings, facts
from openapi_generator.json_schema import (
    ANY,
    BOOLEAN,
    INTEGER,
    NULL,
    NUMBER,
    STRING,
    JSONSchema,
    merge,
    nullable,
    reference,
    with_examples,
)
from yandex_music import JSONType, YandexMusicModel
from yandex_music._client_base import ClientBase, TimestampType, UserIdType
from yandex_music.utils.request_base import TimeoutType
from yandex_music.utils.upload_file import UploadFileType

NAMESPACE: Dict[str, Any] = {
    **vars(yandex_music),
    'ClientBase': ClientBase,
    'TimeoutType': TimeoutType,
    'TimestampType': TimestampType,
    'UploadFileType': UploadFileType,
    'UserIdType': UserIdType,
    'os': os,
}
SEQUENCES = (list, tuple, collections.abc.Sequence)
NONE_TYPE = type(None)
PRIMITIVES: Dict[object, JSONSchema] = {
    NONE_TYPE: NULL,
    str: STRING,
    bool: BOOLEAN,
    int: INTEGER,
    float: NUMBER,
}
SERVICE_FIELDS = {'client', '_id_attrs'}


def camel_case(name: str) -> str:
    """Перевод имени из snake_case в camelCase."""
    first, *rest = name.rstrip('_').split('_')
    return first + ''.join(part.title() for part in rest)


def type_hints(obj: Any) -> Dict[str, Any]:
    """Аннотации объекта с разрешёнными строковыми ссылками на модели."""
    module: str = obj.__module__
    return typing.get_type_hints(obj, vars(sys.modules[module]), NAMESPACE)


def is_model(type_: Any) -> bool:
    """Является ли аннотация классом модели."""
    return isinstance(type_, type) and issubclass(type_, YandexMusicModel)


def model_fields(cls: Any) -> List[Any]:
    """Поля модели, которые соответствуют данным API."""
    return [field for field in dataclasses.fields(cls) if field.name not in SERVICE_FIELDS]


def union_options(type_: Any) -> Tuple[Any, ...]:
    """Варианты Union или сама аннотация."""
    return typing.get_args(type_) if typing.get_origin(type_) is typing.Union else (type_,)


class SchemaBuilder:
    """Построение схем. Модели складываются в components и подключаются через $ref."""

    def __init__(self) -> None:
        """Создаёт построитель с пустым набором схем моделей."""
        self.schemas: Dict[str, JSONSchema] = {}

    def build(self, type_: Any) -> JSONSchema:
        """Схема для аннотации типа."""
        if type_ is Any or type_ == JSONType:
            return ANY
        if type_ in PRIMITIVES:
            return PRIMITIVES[type_]
        if is_model(type_):
            return self._reference(type_, type_.__name__, {})
        if isinstance(type_, type) and issubclass(type_, Enum):
            return {'type': 'string', 'enum': [member.value for member in type_]}
        if isinstance(type_, typing.TypeVar):
            return self.build(type_.__bound__)
        return self._build_generic(type_, typing.get_args(type_))

    def _build_generic(self, type_: Any, args: Tuple[Any, ...]) -> JSONSchema:
        origin: Any = typing.get_origin(type_)
        if origin is typing.Union:
            return self._build_union(args)
        if origin in SEQUENCES:
            return {'type': 'array', 'items': self.build(args[0])}
        if origin is dict:
            return {'type': 'object', 'additionalProperties': self.build(args[1])}
        if origin is typing.Literal:
            return {'enum': list(args)}
        if is_model(origin):
            parameters: Tuple[Any, ...] = origin.__parameters__
            name = origin.__name__ + ''.join(arg.__name__ for arg in args)
            return self._reference(origin, name, dict(zip(parameters, args)))
        raise TypeError(f'Нет схемы для аннотации {type_!r}')

    def _build_union(self, args: Tuple[Any, ...]) -> JSONSchema:
        schemas = [self.build(arg) for arg in args if arg is not NONE_TYPE]
        result = schemas[0]
        for schema in schemas[1:]:
            result = merge(result, schema)
        return nullable(result) if NONE_TYPE in args else result

    def _reference(self, cls: Any, name: str, variables: Dict[Any, Any]) -> JSONSchema:
        """Ссылка на модель. Пустая запись до построения останавливает рекурсию в моделях, ссылающихся на себя."""
        if name not in self.schemas:
            self.schemas[name] = ANY
            self.schemas[name] = self._build_model(cls, variables)
        return reference('schemas', name)

    def _build_model(self, cls: Any, variables: Dict[Any, Any]) -> JSONSchema:
        description, _ = docstrings.split_summary(cls.__doc__)
        if cls.__name__ in facts.RAW_MODELS:
            return {'description': description}
        if cls.__name__ in facts.OPEN_MODELS:
            value = facts.OPEN_MODELS[cls.__name__]
            values = ANY if value is None else self.build(value)
            return {'type': 'object', 'description': description, 'additionalProperties': values}

        hints = type_hints(cls)
        field_docs = docstrings.parse_section(cls.__doc__, 'Attributes')
        examples = docstrings.known_values(cls.__doc__)
        properties: Dict[str, JSONSchema] = {}
        required: List[str] = []
        for field in model_fields(cls):
            if (cls.__name__, field.name) in facts.LIBRARY_ONLY_FIELDS:
                continue

            schema = self.build(_substitute(hints[field.name], variables))
            schema = with_examples(schema, examples.get(field.name.rstrip('_'), []))
            if field_docs.get(field.name, '') != '':
                schema = {**schema, 'description': field_docs[field.name]}

            key = wire_name(cls.__name__, field.name)
            properties[key] = schema
            if field.default is dataclasses.MISSING and field.default_factory is dataclasses.MISSING:
                required.append(key)

        model: JSONSchema = {'type': 'object', 'description': description, 'properties': properties}
        if len(required) > 0:
            model['required'] = required
        return model


def wire_name(model: str, field: str) -> str:
    """Имя поля модели в JSON.

    Подчёркивание в начале библиотека добавляет именам, которые начинаются с цифры.
    """
    return field if model in facts.SNAKE_CASE_MODELS else camel_case(field.lstrip('_'))


def _substitute(type_: Any, variables: Dict[Any, Any]) -> Any:
    """Подстановка параметров обобщённой модели, например `T` в `List[T]`."""
    if type_ in variables:
        return variables[type_]

    origin: Optional[Any] = typing.get_origin(type_)
    if origin is list and len(variables) > 0:
        generic: Any = List
        return generic[_substitute(typing.get_args(type_)[0], variables)]
    return type_
