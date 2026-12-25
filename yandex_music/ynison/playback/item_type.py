import enum


class ItemType(enum.Enum):
    """Тип элемента очереди.

    Attributes:
        UNSPECIFIED: Не указан или неизвестен библиотеке.
        TRACK: Трек из каталога.
        LOCAL_TRACK: Локальный трек с устройства.
        INFINITE: Бесконечный поток: нейромузыка или FM-радио.
        VIDEO_CLIP: Видеоклип.
    """

    UNSPECIFIED = 'unspecified'
    TRACK = 'track'
    LOCAL_TRACK = 'local_track'
    INFINITE = 'infinite'
    VIDEO_CLIP = 'video_clip'
