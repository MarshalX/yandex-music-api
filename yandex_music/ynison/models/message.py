import dataclasses
from copy import deepcopy
from functools import lru_cache, wraps
from types import MappingProxyType, MethodType
from typing import TYPE_CHECKING, Callable, Dict, FrozenSet, List, Mapping, Optional, Set, Tuple, Type, TypeVar

import betterproto
from typing_extensions import Self, override

from yandex_music.ynison._protocol.json_object import is_array, is_object
from yandex_music.ynison.models._unknown_fields import remember_unknown_fields

MessageT = TypeVar('MessageT', bound='YnisonMessage')

_GROUP_STATES = ('_group_map', '_group_current')
_ONEOF_NAMES: Set[str] = set()
_read_attribute = object.__getattribute__
_INT64_TYPES = frozenset({betterproto.TYPE_INT64, betterproto.TYPE_UINT64})
_FLOAT_TYPES = frozenset({betterproto.TYPE_DOUBLE, betterproto.TYPE_FLOAT})


class UnknownEnumValue(int):
    """Значение перечисления, которое неизвестно библиотеке.

    Равно значению по умолчанию и помнит исходное значение от сервера.

    Attributes:
        raw_value (:obj:`object`): Исходное значение от сервера.
    """

    raw_value: object

    def __new__(cls, raw_value: object) -> Self:
        """Создаёт значение по умолчанию с исходным значением от сервера.

        Args:
            raw_value: Исходное значение от сервера.
        """
        result = super().__new__(cls, 0)
        result.raw_value = raw_value

        return result


@lru_cache(maxsize=1024)
def _get_field_name(key: str) -> str:
    return betterproto.safe_snake_case(key)


@lru_cache(maxsize=None)
def _get_enum_numbers(enum_class: Type[betterproto.Enum]) -> FrozenSet[int]:
    return frozenset(member.value for member in enum_class)


def _is_known_enum_value(enum_class: Type[betterproto.Enum], value: object) -> bool:
    if isinstance(value, str):
        return value in enum_class.__members__

    return isinstance(value, int) and value in _get_enum_numbers(enum_class)


def _keep(value: object) -> object:
    return value


def _parse_int64(value: object) -> int:
    if not isinstance(value, (int, float, str)):
        raise TypeError(f'Ожидалось число, получено {type(value).__name__}')

    return int(value)


def _parse_float(value: object) -> object:
    return float(value) if isinstance(value, str) else value


def _get_enum_parser(enum_class: Type[betterproto.Enum]) -> Callable[[object], object]:
    return lambda value: enum_class.from_string(value) if isinstance(value, str) else value


def _parse_message(message: MessageT, value: object) -> MessageT:
    if not is_object(value):
        raise TypeError(f'Ожидался объект {type(message).__name__}, получено {type(value).__name__}')

    return message.from_dict(value)


@dataclasses.dataclass(frozen=True)
class _Field:
    name: str
    parse: Callable[[object], object]
    make_default: Callable[[], object]
    is_repeated: bool
    is_grouped: bool
    message_class: Optional[Type['YnisonMessage']]
    enum_class: Optional[Type[betterproto.Enum]]

    def is_known(self, value: object) -> bool:
        return self.enum_class is None or _is_known_enum_value(self.enum_class, value)


def _make_field(field: 'dataclasses.Field[object]', field_class: type, make_default: Callable[[], object]) -> _Field:
    metadata = betterproto.FieldMetadata.get(field)
    is_enum = issubclass(field_class, betterproto.Enum)
    parse: Callable[[object], object] = _keep

    if metadata.proto_type in _INT64_TYPES:
        parse = _parse_int64
    elif metadata.proto_type in _FLOAT_TYPES:
        parse = _parse_float
    elif is_enum:
        parse = _get_enum_parser(field_class)

    return _Field(
        name=field.name,
        parse=parse,
        make_default=make_default,
        is_repeated=make_default is list,
        is_grouped=metadata.group is not None,
        message_class=field_class if issubclass(field_class, YnisonMessage) else None,
        enum_class=field_class if is_enum else None,
    )


@dataclasses.dataclass(frozen=True)
class _Template:
    """Содержимое пустого сообщения. Создание по нему в разы быстрее конструктора `betterproto`."""

    values: Mapping[str, object]
    lists: Tuple[str, ...]
    groups: Mapping[str, Mapping[str, object]]
    messages: Mapping[str, Type['YnisonMessage']]


_FIELDS: Dict[Type['YnisonMessage'], Mapping[str, _Field]] = {}


@lru_cache(maxsize=None)
def _get_template(message_class: Type['YnisonMessage']) -> _Template:
    content: Dict[str, object] = dict(vars(message_class()))

    return _Template(
        values=content,
        lists=tuple(name for name, value in content.items() if isinstance(value, list)),
        groups={name: value for name, value in content.items() if is_object(value)},
        messages={name: type(value) for name, value in content.items() if isinstance(value, YnisonMessage)},
    )


def _create_message(message_class: Type[MessageT]) -> MessageT:
    template = _get_template(message_class)
    message = object.__new__(message_class)
    content = message.__dict__
    content.update(template.values)

    for name in template.lists:
        content[name] = []
    for name, group in template.groups.items():
        content[name] = dict(group)
    for name, nested_class in template.messages.items():
        content[name] = _create_message(nested_class)

    return message


class _FromDict:
    """Метод `from_dict`: на экземпляре заполняет его, на классе создаёт новое сообщение."""

    def __init__(self, fill: Callable[[MessageT, Mapping[str, object]], MessageT]) -> None:
        self._fill: Callable[..., object] = fill

    def __get__(
        self, instance: Optional['YnisonMessage'], owner: Type['YnisonMessage']
    ) -> Callable[[Mapping[str, object]], object]:
        if instance is not None:
            return MethodType(self._fill, instance)

        @wraps(self._fill)
        def create(value: Mapping[str, object]) -> object:
            return self._fill(_create_message(owner), value)

        return create


class YnisonMessage(betterproto.Message):
    """Базовый класс сообщений Ynison.

    Сохраняет поля и значения перечислений, которые неизвестны библиотеке, и возвращает их серверу
    при сериализации. Неизвестное значение перечисления хранится в поле
    как :class:`UnknownEnumValue`.

    Присвоение поля из oneof отбрасывает неизвестные поля: любое из них могло быть вариантом того же oneof.
    Невыбранное поле oneof читается как пустое сообщение при любой версии `betterproto`.
    """

    _unknown_values: Mapping[str, object] = MappingProxyType({})
    _parsed_oneofs: Mapping[str, object] = MappingProxyType({})

    if not TYPE_CHECKING and '__getattribute__' in vars(betterproto.Message):

        def __init_subclass__(cls, **kwargs: object) -> None:
            """Запоминает поля oneof: их выбор проверяет `betterproto`."""
            super().__init_subclass__(**kwargs)

            for name, field in vars(cls).items():
                if isinstance(field, dataclasses.Field) and betterproto.FieldMetadata.get(field).group is not None:
                    _ONEOF_NAMES.add(name)

        def __getattribute__(self, name: str) -> object:
            """Читает заполненное поле напрямую: `betterproto` на каждом чтении заново проверяет oneof."""
            if name in _ONEOF_NAMES:
                return super().__getattribute__(name)

            value = _read_attribute(self, name)

            return value if value is not betterproto.PLACEHOLDER else self._read_default(name)

        def __getattr__(self, name: str) -> object:
            """Возвращает пустое сообщение вместо невыбранного поля oneof."""
            field = self._get_fields().get(name) if not name.startswith('_') else None
            if field is None or not field.is_grouped:
                raise AttributeError(f'{type(self).__name__!r} object has no attribute {name!r}')

            return _create_message(field.message_class)

        def _read_default(self, name: str) -> object:
            field = self._get_fields()[name]
            is_message = field.message_class is not None and not field.is_repeated
            value = _create_message(field.message_class) if is_message else field.make_default()
            self.__dict__[name] = value

            return value

    def __copy__(self) -> Self:
        """Создаёт копию, которая не делит с исходным сообщением выбор полей oneof."""
        result = object.__new__(type(self))
        result.__dict__.update(self.__dict__)

        for name in _GROUP_STATES:
            if name in self.__dict__:
                result.__dict__[name] = dict(self.__dict__[name])

        return result

    def __deepcopy__(self, memo: Dict[int, object]) -> Self:
        """Создаёт независимую копию вместе с неизвестными значениями."""
        result = self.__copy__()
        memo[id(self)] = result
        memo[id(betterproto.PLACEHOLDER)] = betterproto.PLACEHOLDER

        for name, value in self.__dict__.items():
            if name not in _GROUP_STATES:
                result.__dict__[name] = deepcopy(value, memo)

        return result

    @override
    def from_dict(self, value: Mapping[str, object]) -> Self:
        """Заполняет сообщение из словаря. Вызов на классе создаёт новое сообщение.

        Args:
            value: Словарь с полями сообщения.

        Returns:
            Заполненное сообщение: это же или новое.
        """
        fields = self._get_fields()
        unknown_values: Dict[str, object] = {}
        self._serialized_on_wire = True

        for key, item in value.items():
            field = fields.get(_get_field_name(key))

            if field is None:
                unknown_values[key] = item
            elif item is not None and field.is_known(item):
                self._fill_field(field, item)
            elif item is not None:
                unknown_values[key] = item

        if len(unknown_values) > 0:
            self._remember_unknown_values(unknown_values)

        return self

    if not TYPE_CHECKING:
        from_dict = _FromDict(from_dict)

    def _get_fields(self) -> Mapping[str, _Field]:
        fields = _FIELDS.get(type(self))
        if fields is None and dataclasses.is_dataclass(self):
            classes: Dict[str, type] = self._betterproto.cls_by_field
            defaults: Dict[str, Callable[[], object]] = self._betterproto.default_gen
            fields = {
                field.name: _make_field(field, classes[field.name], defaults[field.name])
                for field in dataclasses.fields(self)
            }
            _FIELDS[type(self)] = fields

        return fields if fields is not None else {}

    def _fill_field(self, field: _Field, value: object) -> None:
        result: object
        if field.is_repeated:
            result = self._parse_items(field, value)
        elif field.message_class is not None:
            result = _parse_message(getattr(self, field.name), value)
        else:
            result = field.parse(value)

        if field.is_grouped:
            setattr(self, field.name, result)
        else:
            self.__dict__[field.name] = result

    def _parse_items(self, field: _Field, value: object) -> List[object]:
        if not is_array(value):
            raise TypeError(f'Ожидался список {field.name}, получено {type(value).__name__}')

        message_class = field.message_class
        if message_class is None:
            return [field.parse(item) for item in value]

        return [*getattr(self, field.name), *(_parse_message(_create_message(message_class), item) for item in value)]

    @override
    def to_dict(
        self,
        casing: Optional[betterproto.Casing] = None,
        include_default_values: bool = False,
    ) -> Dict[str, object]:
        """Преобразует сообщение в словарь вместе с неизвестными значениями.

        Args:
            casing: Стиль именования ключей. По умолчанию camelCase.
            include_default_values: Включать ли поля со значениями по умолчанию.

        Returns:
            :obj:`dict`: Словарь с полями сообщения.
        """
        result: Dict[str, object] = (
            super().to_dict(include_default_values=include_default_values)
            if casing is None
            else super().to_dict(casing, include_default_values)
        )

        if len(self._unknown_values) == 0:
            return result

        unknown_values = {key: item for key, item in self._unknown_values.items() if self._is_still_unknown(key)}
        unknown_names = {_get_field_name(key) for key in unknown_values}
        known_values = {key: item for key, item in result.items() if _get_field_name(key) not in unknown_names}

        return {**known_values, **deepcopy(unknown_values)}

    def evolve(self, **changes: object) -> Self:
        """Создаёт копию сообщения с изменёнными полями.

        Args:
            **changes: Новые значения полей.

        Returns:
            Копия, сохраняющая неизвестные значения остальных полей.

        Raises:
            :obj:`TypeError`: Если такого поля нет в сообщении.
        """
        unexpected_names = changes.keys() - self._betterproto.cls_by_field.keys()
        if len(unexpected_names) > 0:
            raise TypeError(f'Неизвестные поля {type(self).__name__}: {sorted(unexpected_names)}')

        result = self.__copy__()

        for name, value in changes.items():
            setattr(result, name, value)

        return result

    def _remember_unknown_values(self, unknown_values: Mapping[str, object]) -> None:
        field_names = self._betterproto.cls_by_field.keys()
        unknown_fields: Dict[str, object] = {}

        for key, item in unknown_values.items():
            name = _get_field_name(key)

            if name in field_names:
                setattr(self, name, UnknownEnumValue(item))
            else:
                unknown_fields[key] = item

        self._unknown_values = {**self._unknown_values, **unknown_values}
        self._parsed_oneofs = self._get_group_state()
        remember_unknown_fields(type(self), unknown_fields)

    def _is_still_unknown(self, key: str) -> bool:
        field_classes: Dict[str, type] = self._betterproto.cls_by_field
        name = _get_field_name(key)

        if name in field_classes:
            return isinstance(getattr(self, name), UnknownEnumValue)

        return self._get_group_state() == self._parsed_oneofs

    def _get_group_state(self) -> Dict[str, object]:
        return next((dict(self.__dict__[name]) for name in _GROUP_STATES if name in self.__dict__), {})
