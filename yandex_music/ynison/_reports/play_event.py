import enum
from dataclasses import dataclass
from typing import Optional

from yandex_music.ynison._reports.tracked_play import ChangeReason, TrackedPlay


class PlayEventKind(enum.Enum):
    """Вид события прослушивания.

    Attributes:
        STARTED: Прослушивание началось.
        PROGRESS: Пора сохранить позицию.
        ENDED: Прослушивание закончилось.
    """

    STARTED = 'started'
    PROGRESS = 'progress'
    ENDED = 'ended'


@dataclass(frozen=True)
class PlayEvent:
    """Класс, представляющий событие прослушивания.

    Attributes:
        kind (:obj:`yandex_music.ynison._reports.play_event.PlayEventKind`): Вид события.
        play (:obj:`yandex_music.ynison._reports.tracked_play.TrackedPlay`): Прослушивание на момент события.
        at_ms (:obj:`int`): Unix-время события в миллисекундах.
        reason (:obj:`yandex_music.ynison._reports.tracked_play.ChangeReason`, optional): Причина окончания.
    """

    kind: PlayEventKind
    play: TrackedPlay
    at_ms: int
    reason: Optional[ChangeReason] = None
