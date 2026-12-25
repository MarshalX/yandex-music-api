"""Базовый класс сообщений Ynison v2."""

from copy import copy
from dataclasses import dataclass, field, fields
from functools import lru_cache
from typing import Dict, Set, Tuple, Type

from typing_extensions import Self, TypeGuard, override

from yandex_music import JSONType
from yandex_music.ynison.models._unknown_fields import remember_unknown_fields
from yandex_music.ynison.models.v2._codec import (
    EnumCodec,
    ValueCodec,
    YnisonMessageError,
    get_wire,
    unexpected_type,
)


@dataclass
class YnisonV2Message:
    """Базовый класс сообщений Ynison v2.

    Необязательные поля и вложенные сообщения, которых нет в данных, равны :obj:`None`. Поля и
    значения перечислений, которые неизвестны библиотеке, сохраняются и возвращаются при сериализации.
    """

    _unknown_fields: Dict[str, JSONType] = field(default_factory=dict, init=False, repr=False)
    _unknown_enum_values: Dict[str, JSONType] = field(default_factory=dict, init=False, repr=False)

    @classmethod
    def from_dict(cls, data: object) -> Self:
        """Создаёт сообщение из данных JSON.

        Имена полей принимаются в snake_case и camelCase, :obj:`None` равносилен отсутствию поля.

        Args:
            data (:obj:`object`): Словарь с полями сообщения.

        Returns:
            Сообщение.

        Raises:
            YnisonMessageError: Если данные не соответствуют формату сообщения.
        """
        if not _is_json_object(data):
            raise unexpected_type('объект', data)

        message = cls()
        wire_fields = _get_wire_fields_by_key(cls)

        for key, value in data.items():
            wire_field = wire_fields.get(key)

            if wire_field is None:
                message._unknown_fields[key] = value
            elif value is not None:
                message._decode_field(wire_field, value)

        if len(message._unknown_fields) > 0:
            remember_unknown_fields(cls, message._unknown_fields)

        message._validate_oneofs()

        return message

    def to_dict(self) -> Dict[str, JSONType]:
        """Преобразует сообщение в данные для JSON.

        Обязательные поля отправляются всегда, даже со значением по умолчанию. Поля, равные
        :obj:`None`, пропускаются.

        Returns:
            :obj:`dict`: Словарь с полями сообщения в snake_case.

        Raises:
            YnisonMessageError: Если значения полей не соответствуют формату сообщения.
        """
        self._validate_oneofs()
        result: Dict[str, JSONType] = {}

        for wire_field in _get_wire_fields(type(self)):
            value: object = getattr(self, wire_field.name)

            if value is not None or not wire_field.is_optional:
                result[wire_field.key] = self._encode_field(wire_field, value)

        return {**result, **self._unknown_fields}

    def has_unknown_fields(self) -> bool:
        """Проверяет, пришли ли в сообщении поля, которые неизвестны библиотеке.

        Returns:
            :obj:`bool`: Есть ли неизвестные поля. Вложенные сообщения не проверяются.
        """
        return len(self._unknown_fields) > 0

    def evolve(self, **changes: object) -> Self:
        """Создаёт копию сообщения с изменёнными полями.

        Вложенные сообщения и списки не копируются. В отличие от :func:`dataclasses.replace`,
        неизвестные поля и значения перечислений сохраняются.

        Args:
            **changes: Новые значения полей.

        Returns:
            Копия сообщения.

        Raises:
            TypeError: Если поля с таким именем нет.
        """
        names = {wire_field.name for wire_field in _get_wire_fields(type(self))}
        extra_names = sorted(set(changes) - names)
        if len(extra_names) > 0:
            raise TypeError(f'{type(self).__name__} не содержит полей: {", ".join(extra_names)}')

        result = copy(self)
        result.__dict__.update(
            _unknown_fields=dict(self._unknown_fields),
            _unknown_enum_values=dict(self._unknown_enum_values),
        )

        for name, value in changes.items():
            setattr(result, name, value)

        return result

    def _decode_field(self, wire_field: '_WireField', value: JSONType) -> None:
        codec = wire_field.codec

        try:
            decoded = codec.decode(value)
        except YnisonMessageError as error:
            raise error.within(wire_field.key) from None

        if isinstance(codec, EnumCodec) and decoded is codec.unrecognized:
            self._unknown_enum_values[wire_field.name] = value

        setattr(self, wire_field.name, decoded)

    def _encode_field(self, wire_field: '_WireField', value: object) -> JSONType:
        codec = wire_field.codec

        if isinstance(codec, EnumCodec) and value is codec.unrecognized:
            unknown_value = self._unknown_enum_values.get(wire_field.name)
            if unknown_value is not None:
                return unknown_value

        try:
            return codec.encode(value)
        except YnisonMessageError as error:
            raise error.within(wire_field.key) from None

    def _validate_oneofs(self) -> None:
        chosen: Set[str] = set()

        for name, oneof in _get_oneof_fields(type(self)):
            if getattr(self, name) is None:
                continue

            if oneof in chosen:
                raise YnisonMessageError(f'в oneof {oneof} заполнено больше одного поля')

            chosen.add(oneof)


class MessageCodec(ValueCodec):
    """Преобразование вложенных сообщений."""

    def __init__(self, message_class: Type[YnisonV2Message]) -> None:
        self._message_class = message_class

    @override
    def decode(self, value: JSONType) -> YnisonV2Message:
        return self._message_class.from_dict(value)

    @override
    def encode(self, value: object) -> JSONType:
        if not isinstance(value, self._message_class):
            raise unexpected_type(self._message_class.__name__, value)

        return value.to_dict()


class _WireField:
    def __init__(self, name: str, codec: ValueCodec, *, is_optional: bool) -> None:
        self.name = name
        self.key = name.rstrip('_')
        self.codec = codec
        self.is_optional = is_optional


def _is_json_object(value: object) -> TypeGuard[Dict[str, JSONType]]:
    return isinstance(value, dict)


def _to_camel_case(name: str) -> str:
    first, *rest = name.split('_')

    return first + ''.join(word.capitalize() for word in rest)


@lru_cache(maxsize=None)
def _get_wire_fields(message_class: Type[YnisonV2Message]) -> Tuple[_WireField, ...]:
    described = [(item, get_wire(item.metadata)) for item in fields(message_class)]

    return tuple(
        _WireField(item.name, description.codec, is_optional=item.default is None)
        for item, description in described
        if description is not None
    )


@lru_cache(maxsize=None)
def _get_wire_fields_by_key(message_class: Type[YnisonV2Message]) -> Dict[str, _WireField]:
    wire_fields = _get_wire_fields(message_class)

    return {
        **{_to_camel_case(wire_field.key): wire_field for wire_field in wire_fields},
        **{wire_field.key: wire_field for wire_field in wire_fields},
    }


@lru_cache(maxsize=None)
def _get_oneof_fields(message_class: Type[YnisonV2Message]) -> Tuple[Tuple[str, str], ...]:
    described = [(item.name, get_wire(item.metadata)) for item in fields(message_class)]

    return tuple(
        (name, description.oneof)
        for name, description in described
        if description is not None and description.oneof is not None
    )
