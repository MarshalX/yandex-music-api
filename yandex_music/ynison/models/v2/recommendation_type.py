"""Перечисление RecommendationType."""

from enum import Enum


class RecommendationType(Enum):
    """Способ попадания видеоклипа в очередь.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        UNSPECIFIED: Не указан.
        RECOMMENDED: Клип пришёл из рекомендаций.
        ON_DEMAND: Клип явно выбран пользователем.
        SEARCH: Клип выбран из поиска.
        ARTIST: Клип выбран с экрана артиста.
        OWN: Клип выбран из собственной коллекции.
        EDITORIAL_CHOICE: Клип из блока рекомендаций на странице трендов.
    """

    UNRECOGNIZED = -1
    UNSPECIFIED = 0
    RECOMMENDED = 1
    ON_DEMAND = 2
    SEARCH = 3
    ARTIST = 4
    OWN = 5
    EDITORIAL_CHOICE = 6
