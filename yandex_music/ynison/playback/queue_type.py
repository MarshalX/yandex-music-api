import enum


class QueueType(enum.Enum):
    """Тип очереди.

    Attributes:
        EMPTY: Пустая очередь.
        TRACKS: Треки из любых источников, в том числе с продолжением рекомендациями волны.
        GENERATIVE: Поток нейромузыки.
        FM_RADIO: Поток FM-радио.
        VIDEO_CLIPS: Видеоклипы.
        LOCAL_TRACKS: Локальные треки с устройства.
        UNKNOWN: Очередь, которой нет в библиотеке. Править её нельзя, серверу она возвращается без изменений.
    """

    EMPTY = 'empty'
    TRACKS = 'tracks'
    GENERATIVE = 'generative'
    FM_RADIO = 'fm_radio'
    VIDEO_CLIPS = 'video_clips'
    LOCAL_TRACKS = 'local_tracks'
    UNKNOWN = 'unknown'
