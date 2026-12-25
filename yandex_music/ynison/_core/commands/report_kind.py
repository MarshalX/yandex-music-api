import enum


class ReportKind(enum.Enum):
    """Часть состояния, которую изменила команда.

    Attributes:
        STATUS: Статус воспроизведения.
        OPTIONS: Повтор или перемешивание.
        STATE: Очередь или текущий элемент.
    """

    STATUS = 'status'
    OPTIONS = 'options'
    STATE = 'state'
