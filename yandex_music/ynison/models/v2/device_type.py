"""Перечисление DeviceType."""

from enum import Enum


class DeviceType(Enum):
    """Тип устройства.

    Attributes:
        UNRECOGNIZED: Значение, которое неизвестно библиотеке. При отправке заменяется исходным значением.
        UNSPECIFIED: Не указан.
        WEB: Браузер.
        ANDROID: Android-телефон/планшет.
        IOS: iOS-телефон/планшет.
        SMART_SPEAKER: Умная колонка.
        WEB_TV: Web-телевизор.
        ANDROID_TV: Android-телевизор.
        APPLE_TV: Apple-телевизор.
        ANDROID_WEAR: Android-часы.
        WEB_DESKTOP: Desktop-приложение веба для Windows.
    """

    UNRECOGNIZED = -1
    UNSPECIFIED = 0
    WEB = 1
    ANDROID = 2
    IOS = 3
    SMART_SPEAKER = 4
    WEB_TV = 5
    ANDROID_TV = 6
    APPLE_TV = 7
    ANDROID_WEAR = 8
    WEB_DESKTOP = 9
