"""Модель StartFromLastPlayable."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import INT64, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class StartFromLastPlayable(YnisonV2Message):
    """Начать с последнего трека в playable_list.

    Attributes:
        initial_position_ms (:obj:`int`, optional):
            Начальная позиция воспроизведения в мс. Если не задана - с начала трека.
    """

    initial_position_ms: Optional[int] = field(default=None, metadata=wire(INT64))
