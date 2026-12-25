"""Модель StartFromIndex."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import INT64, UINT32, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class StartFromIndex(YnisonV2Message):
    """Начать с трека по индексу в playable_list.

    Attributes:
        initial_index (:obj:`int`): Индекс текущего трека в playable_list (в оригинальном порядке).
        live_index (:obj:`int`): Индекс границы live-части очереди. Может указывать на первый трек после initial.
        initial_position_ms (:obj:`int`, optional):
            Начальная позиция воспроизведения в мс. Если не задана - с начала трека.
    """

    initial_index: int = field(default=0, metadata=wire(UINT32))
    live_index: int = field(default=0, metadata=wire(UINT32))
    initial_position_ms: Optional[int] = field(default=None, metadata=wire(INT64))
