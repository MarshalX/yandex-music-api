import enum


class Capability(enum.Enum):
    """Действие, которое поддерживает протокол подключения.

    Attributes:
        PLAYBACK: Пауза, продолжение, перемотка и переключение треков.
        PLAYBACK_SPEED: Скорость воспроизведения.
        REPEAT: Режим повтора.
        SHUFFLE: Перемешивание.
        EDIT_QUEUE: Добавление, удаление и перемещение элементов очереди.
        PLAY_QUEUE: Запуск готовой очереди на активном устройстве.
        START_SOURCE: Запуск источника, который активное устройство раскрывает само.
        VOLUME: Громкость.
        TRANSFER: Передача воспроизведения другому устройству.
        MUTE_EVENTS: Отключение событий, пока устройство не активно.
        PRIVATE_GROUP: Подключение отдельной группой.
        SPECTATOR: Подключение наблюдателем.
    """

    PLAYBACK = 'playback'
    PLAYBACK_SPEED = 'playback_speed'
    REPEAT = 'repeat'
    SHUFFLE = 'shuffle'
    EDIT_QUEUE = 'edit_queue'
    PLAY_QUEUE = 'play_queue'
    START_SOURCE = 'start_source'
    VOLUME = 'volume'
    TRANSFER = 'transfer'
    MUTE_EVENTS = 'mute_events'
    PRIVATE_GROUP = 'private_group'
    SPECTATOR = 'spectator'
