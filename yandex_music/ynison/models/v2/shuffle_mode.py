"""Перечисление ShuffleMode."""

from enum import Enum


class ShuffleMode(Enum):
    """Режим шаффла.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        SHUFFLE_MODE_OFF_BY_DEFAULT: Шаффл выключен.
        SHUFFLE_MODE_ON: Шаффл включён.
    """

    UNRECOGNIZED = -1
    SHUFFLE_MODE_OFF_BY_DEFAULT = 0
    SHUFFLE_MODE_ON = 1
