"""Преобразование отдельных значений Ynison v2 в JSON и обратно."""

import math
from abc import ABC, abstractmethod
from enum import Enum
from typing import Callable, List, Mapping, Optional, Sequence, Type, TypeVar

from typing_extensions import override

from yandex_music import JSONType
from yandex_music.exceptions import YnisonError
from yandex_music.ynison._protocol.json_object import is_array

UNRECOGNIZED = 'UNRECOGNIZED'

_WIRE_KEY = 'wire'
_T = TypeVar('_T')
_R = TypeVar('_R')


class YnisonMessageError(YnisonError, ValueError):
    """Класс исключения, вызываемого, когда данные не соответствуют формату Ynison v2.

    Attributes:
        reason (:obj:`str`): Причина ошибки. Само значение в текст не попадает.
        path (:obj:`str`): Путь до значения, например ``queue.wave_queue.playable_list[0]``.
    """

    def __init__(self, reason: str, path: str = '') -> None:
        super().__init__(reason if path == '' else f'{path}: {reason}')
        self.reason = reason
        self.path = path

    def within(self, parent: str) -> 'YnisonMessageError':
        """Создаёт такую же ошибку с путём относительно родителя.

        Args:
            parent (:obj:`str`): Имя поля или индекс элемента, внутри которого произошла ошибка.

        Returns:
            :class:`YnisonMessageError`: Ошибка с дополненным путём.
        """
        separator = '' if self.path == '' or self.path.startswith('[') else '.'

        return YnisonMessageError(self.reason, f'{parent}{separator}{self.path}')


def unexpected_type(expected: str, value: object) -> YnisonMessageError:
    """Создаёт ошибку о неподходящем типе значения.

    Args:
        expected (:obj:`str`): Название ожидаемого типа.
        value (:obj:`object`): Полученное значение.

    Returns:
        :class:`YnisonMessageError`: Ошибка с названиями типов.
    """
    return YnisonMessageError(f'ожидается {expected}, получено {type(value).__name__}')


def _drop_zero_fraction(value: object) -> object:
    return int(value) if isinstance(value, float) and value.is_integer() else value


def _convert_item(index: int, item: _T, convert: Callable[[_T], _R]) -> _R:
    try:
        return convert(item)
    except YnisonMessageError as error:
        raise error.within(f'[{index}]') from None


def _convert_items(items: Sequence[_T], convert: Callable[[_T], _R]) -> List[_R]:
    return [_convert_item(index, item, convert) for index, item in enumerate(items)]


class ValueCodec(ABC):
    """Преобразование значения одного поля."""

    @abstractmethod
    def decode(self, value: JSONType) -> object:
        """Разбирает значение из JSON.

        Args:
            value (:obj:`JSONType`): Значение из JSON.

        Returns:
            :obj:`object`: Значение поля модели.
        """

    @abstractmethod
    def encode(self, value: object) -> JSONType:
        """Готовит значение поля к отправке.

        Args:
            value (:obj:`object`): Значение поля модели.

        Returns:
            :obj:`JSONType`: Значение для JSON.
        """


class StringCodec(ValueCodec):
    """Преобразование строк."""

    @override
    def decode(self, value: JSONType) -> str:
        return self.encode(value)

    @override
    def encode(self, value: object) -> str:
        if not isinstance(value, str):
            raise unexpected_type('строка', value)

        return value


class BoolCodec(ValueCodec):
    """Преобразование логических значений."""

    @override
    def decode(self, value: JSONType) -> bool:
        return self.encode(value)

    @override
    def encode(self, value: object) -> bool:
        if not isinstance(value, bool):
            raise unexpected_type('логическое значение', value)

        return value


class DoubleCodec(ValueCodec):
    """Преобразование дробных чисел. Принимает числа и строки."""

    @override
    def decode(self, value: JSONType) -> float:
        if not isinstance(value, str):
            return self.encode(value)

        try:
            number = float(value)
        except ValueError:
            raise YnisonMessageError('строка не является числом') from None

        return self.encode(number)

    @override
    def encode(self, value: object) -> float:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise unexpected_type('число', value)

        try:
            number = float(value)
        except OverflowError:
            raise YnisonMessageError('число вне допустимого диапазона') from None

        if not math.isfinite(number):
            raise YnisonMessageError('ожидается конечное число')

        return number


class IntegerCodec(ValueCodec):
    """Преобразование целых чисел. Принимает числа и строки."""

    def __init__(self, minimum: int, maximum: int, *, as_string: bool = False) -> None:
        self._minimum = minimum
        self._maximum = maximum
        self._as_string = as_string

    @override
    def decode(self, value: JSONType) -> int:
        if not isinstance(value, str):
            return self._validate(_drop_zero_fraction(value))

        try:
            number = int(value)
        except ValueError:
            raise YnisonMessageError('строка не является целым числом') from None

        return self._validate(number)

    @override
    def encode(self, value: object) -> JSONType:
        number = self._validate(value)

        return str(number) if self._as_string else number

    def _validate(self, value: object) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise unexpected_type('целое число', value)

        if not self._minimum <= value <= self._maximum:
            raise YnisonMessageError('число вне допустимого диапазона')

        return value


class EnumCodec(ValueCodec):
    """Преобразование перечислений. Принимает имена и номера, отправляет имена."""

    def __init__(self, enum_class: Type[Enum]) -> None:
        self.unrecognized = enum_class[UNRECOGNIZED]
        self._enum_class = enum_class
        self._names = {member: name for name, member in enum_class.__members__.items()}

    @override
    def decode(self, value: JSONType) -> Enum:
        if isinstance(value, str):
            return self._enum_class.__members__.get(value, self.unrecognized)

        if isinstance(value, bool) or not isinstance(value, int):
            raise unexpected_type('имя или номер значения перечисления', value)

        try:
            return self._enum_class(value)
        except ValueError:
            return self.unrecognized

    @override
    def encode(self, value: object) -> str:
        if not isinstance(value, self._enum_class):
            raise unexpected_type(self._enum_class.__name__, value)

        if value is self.unrecognized:
            raise YnisonMessageError(f'{UNRECOGNIZED} нельзя отправить: исходное значение неизвестно')

        return self._names[value]


class RepeatedCodec(ValueCodec):
    """Преобразование списков."""

    def __init__(self, item_codec: ValueCodec) -> None:
        self._item_codec = item_codec

    @override
    def decode(self, value: JSONType) -> List[object]:
        if not isinstance(value, list):
            raise unexpected_type('список', value)

        return _convert_items(value, self._item_codec.decode)

    @override
    def encode(self, value: object) -> List[JSONType]:
        if not is_array(value):
            raise unexpected_type('список', value)

        return _convert_items(value, self._item_codec.encode)


class Wire:
    """Описание поля сообщения в протоколе.

    Attributes:
        codec (:class:`ValueCodec`): Преобразование значения поля.
        oneof (:obj:`str`, optional): Название oneof, в который входит поле.
    """

    def __init__(self, codec: ValueCodec, oneof: Optional[str] = None) -> None:
        self.codec = codec
        self.oneof = oneof


def wire(codec: ValueCodec, oneof: Optional[str] = None) -> Mapping[str, Wire]:
    """Создаёт метаданные поля dataclass.

    Args:
        codec (:class:`ValueCodec`): Преобразование значения поля.
        oneof (:obj:`str`, optional): Название oneof, в который входит поле.

    Returns:
        Метаданные для :func:`dataclasses.field`.
    """
    return {_WIRE_KEY: Wire(codec, oneof)}


def get_wire(metadata: Mapping[str, object]) -> Optional[Wire]:
    """Достаёт описание поля из метаданных dataclass.

    Args:
        metadata (:obj:`Mapping`): Метаданные поля.

    Returns:
        :class:`Wire`, optional: Описание или :obj:`None`, если поля нет в протоколе.
    """
    value = metadata.get(_WIRE_KEY)

    return value if isinstance(value, Wire) else None


def first_set(*branches: Optional[_T]) -> Optional[_T]:
    """Выбирает заполненное поле oneof.

    Args:
        *branches (:obj:`object`, optional): Значения всех полей oneof.

    Returns:
        Первое заполненное значение или :obj:`None`.
    """
    return next((branch for branch in branches if branch is not None), None)


STRING = StringCodec()
BOOL = BoolCodec()
DOUBLE = DoubleCodec()
UINT32 = IntegerCodec(0, 2**32 - 1)
INT64 = IntegerCodec(-(2**63), 2**63 - 1, as_string=True)
