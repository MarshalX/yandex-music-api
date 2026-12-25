"""Модель TrackSourceWithKey."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import UINT32, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.track_source import TrackSource


@dataclass
class TrackSourceWithKey(YnisonV2Message):
    """Источник треков с ключом.

    Attributes:
        key (:obj:`int`): Ключ источника. Должен быть уникальным в пределах текущего snapshot.
        track_source (:obj:`yandex_music.ynison.models.v2.TrackSource`, optional):
            Источник треков, ссылающихся на ``key``.
    """

    key: int = field(default=0, metadata=wire(UINT32))
    track_source: Optional[TrackSource] = field(default=None, metadata=wire(MessageCodec(TrackSource)))
