"""Модель AddTracksToQueueCommand."""

from dataclasses import dataclass, field
from typing import List, Optional

from yandex_music.ynison.models.v2._codec import UINT32, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.track import Track
from yandex_music.ynison.models.v2.track_source import TrackSource


@dataclass
class AddTracksToQueueCommand(YnisonV2Message):
    """Добавить треки в очередь.

    Attributes:
        tracks (:obj:`list` из :obj:`yandex_music.ynison.models.v2.Track`): Треки для добавления в очередь.
        insert_index (:obj:`int`, optional):
            Позиция вставки в исходном, нешафленном playable_list. Треки вставляются перед элементом с указанным
            индексом. Допустимы значения из диапазона [0, playable_list.size]. Если поле отсутствует - треки добавляются
            в конец.
        track_source (:obj:`yandex_music.ynison.models.v2.TrackSource`, optional):
            Источник попадания трека в волновую очередь.
    """

    tracks: List[Track] = field(default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(Track))))
    insert_index: Optional[int] = field(default=None, metadata=wire(UINT32))
    track_source: Optional[TrackSource] = field(default=None, metadata=wire(MessageCodec(TrackSource)))
