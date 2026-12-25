"""Перечисление SourceType."""

from enum import Enum


class SourceType(Enum):
    """Способ попадания трека в волновую очередь.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        ONLINE_BY_DEFAULT: Трек пришёл из онлайн-рекомендаций.
        OFFLINE: Трек пришёл из офлайн-рекомендаций.
    """

    UNRECOGNIZED = -1
    ONLINE_BY_DEFAULT = 0
    OFFLINE = 1
