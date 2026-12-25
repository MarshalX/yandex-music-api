"""Модель Shuffle."""

from dataclasses import dataclass, field
from typing import List

from yandex_music.ynison.models.v2._codec import UINT32, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class Shuffle(YnisonV2Message):
    """Порядок воспроизведения при включённом шаффле.

    Attributes:
        playable_indices (:obj:`list` из :obj:`int`):
            Перестановка исходных индексов ``playable_list`` в порядок воспроизведения. playable_indices[playback_index]
            содержит индекс элемента в исходном, нешафленном ``playable_list``.

            Список должен иметь тот же размер, что и ``playable_list``, и содержать каждый индекс из диапазона [0,
            playable_list.size) ровно один раз.
    """

    playable_indices: List[int] = field(default_factory=list, metadata=wire(RepeatedCodec(UINT32)))
