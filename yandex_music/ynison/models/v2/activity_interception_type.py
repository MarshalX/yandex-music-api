"""Перечисление ActivityInterceptionType."""

from enum import Enum


class ActivityInterceptionType(Enum):
    """Тактика перехвата активности устройством, отправившим сообщение.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        DO_NOT_INTERCEPT_BY_DEFAULT: Устройство не пытается перехватить активность.
        INTERCEPT_IF_NO_ONE_ACTIVE:
            Устройство становится активным, если на момент обработки активное устройство отсутствует.
        INTERCEPT_EAGER: Устройство получает активность после успешной обработки сообщения.
    """

    UNRECOGNIZED = -1
    DO_NOT_INTERCEPT_BY_DEFAULT = 0
    INTERCEPT_IF_NO_ONE_ACTIVE = 1
    INTERCEPT_EAGER = 2
