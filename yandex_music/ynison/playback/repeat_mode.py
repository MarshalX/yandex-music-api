import enum


class RepeatMode(enum.Enum):
    """Режим повтора.

    Attributes:
        NONE: Без повтора.
        ONE: Повтор текущего трека.
        ALL: Повтор всей очереди.
    """

    NONE = 'none'
    ONE = 'one'
    ALL = 'all'
