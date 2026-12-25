"""Перечисление RepeatMode."""

from enum import Enum


class RepeatMode(Enum):
    """Режим повтора.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        REPEAT_MODE_NONE_BY_DEFAULT: Без повтора.
        REPEAT_MODE_ONE: Повтор одного трека.
        REPEAT_MODE_ALL: Повтор всей сущности.
    """

    UNRECOGNIZED = -1
    REPEAT_MODE_NONE_BY_DEFAULT = 0
    REPEAT_MODE_ONE = 1
    REPEAT_MODE_ALL = 2
