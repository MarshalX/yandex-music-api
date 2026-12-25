"""Перечисление AlbumType."""

from enum import Enum


class AlbumType(Enum):
    """Тип альбома.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        ALBUM_TYPE_UNKNOWN: Неизвестный тип.
        ALBUM_TYPE_SINGLE: Сингл.
        ALBUM_TYPE_COMPILATION: Сборник.
        ALBUM_TYPE_PODCAST: Подкаст.
        ALBUM_TYPE_FAIRY_TALE: Сказка.
        ALBUM_TYPE_AUDIOBOOK: Аудиокнига.
        ALBUM_TYPE_VIDEO_SINGLE: Видеосингл.
        ALBUM_TYPE_VIDEO_ALBUM: Видеоальбом.
        ALBUM_TYPE_RADIO: Радио.
        ALBUM_TYPE_ASMR: АСМР.
        ALBUM_TYPE_NOISE: Шум.
    """

    UNRECOGNIZED = -1
    ALBUM_TYPE_UNKNOWN = 0
    ALBUM_TYPE_SINGLE = 1
    ALBUM_TYPE_COMPILATION = 2
    ALBUM_TYPE_PODCAST = 3
    ALBUM_TYPE_FAIRY_TALE = 4
    ALBUM_TYPE_AUDIOBOOK = 5
    ALBUM_TYPE_VIDEO_SINGLE = 6
    ALBUM_TYPE_VIDEO_ALBUM = 7
    ALBUM_TYPE_RADIO = 8
    ALBUM_TYPE_ASMR = 9
    ALBUM_TYPE_NOISE = 10
