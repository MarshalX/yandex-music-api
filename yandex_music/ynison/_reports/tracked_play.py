import enum
from dataclasses import dataclass

from yandex_music.ynison.playback import Queue, QueueItem


class ChangeReason(enum.Enum):
    """Причина окончания прослушивания. Значения совпадают с полем `changeReason` отчёта.

    Attributes:
        FINISH: Трек доиграл.
        SKIP: Переход к следующему треку.
        BACK_SKIP: Переход к предыдущему треку.
        OTHER_TRACK: Выбран другой трек или другая очередь.
        IN_PROGRESS: Устройство перестало играть, трек не закончен.
    """

    FINISH = 'finish'
    SKIP = 'skip'
    BACK_SKIP = 'back_skip'
    OTHER_TRACK = 'other_track'
    IN_PROGRESS = 'in_progress'


@dataclass(frozen=True)
class TrackedPlay:
    """Класс, представляющий одно прослушивание элемента очереди.

    Attributes:
        id (:obj:`str`): Идентификатор прослушивания, общий для всех его отчётов.
        item (:obj:`yandex_music.ynison.playback.QueueItem`): Элемент очереди.
        queue (:obj:`yandex_music.ynison.playback.Queue`): Очередь на момент начала.
        started_ms (:obj:`int`): Unix-время начала в миллисекундах.
        start_position_ms (:obj:`int`): Позиция начала в миллисекундах.
        position_ms (:obj:`int`): Последняя известная позиция в миллисекундах.
        duration_ms (:obj:`int`): Длительность в миллисекундах. `0`, если неизвестна.
        played_ms (:obj:`int`): Сколько миллисекунд реального времени звучал трек.
        is_repeated (:obj:`bool`): Доиграл ли трек до конца при повторе одного трека.
        was_paused (:obj:`bool`): Была ли пауза.
        was_seeked (:obj:`bool`): Была ли перемотка.
    """

    id: str
    item: QueueItem
    queue: Queue
    started_ms: int
    start_position_ms: int
    position_ms: int
    duration_ms: int
    played_ms: int = 0
    is_repeated: bool = False
    was_paused: bool = False
    was_seeked: bool = False
