import enum


class DeviceType(enum.IntEnum):
    """Тип устройства.

    Attributes:
        UNSPECIFIED: Не указан или неизвестен библиотеке.
        WEB: Браузер.
        ANDROID: Android-телефон или планшет.
        IOS: iOS-телефон или планшет.
        SMART_SPEAKER: Умная колонка.
        WEB_TV: Web-телевизор.
        ANDROID_TV: Android-телевизор.
        APPLE_TV: Apple-телевизор.
        ANDROID_WEAR: Android-часы.
        WEB_DESKTOP: Приложение для компьютера.
    """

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
