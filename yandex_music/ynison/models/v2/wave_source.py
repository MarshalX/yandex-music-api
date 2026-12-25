"""Модель WaveSource."""

from dataclasses import dataclass, field
from typing import List

from yandex_music.ynison.models.v2._codec import STRING, EnumCodec, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message
from yandex_music.ynison.models.v2.source_type import SourceType


@dataclass
class WaveSource(YnisonV2Message):
    """Определяет волновой источник попадания трека в очередь.

    Attributes:
        source_type (:obj:`yandex_music.ynison.models.v2.SourceType`):
            Определяет способ попадания трека в волновую очередь.
        seeds (:obj:`list` из :obj:`str`): Список сидов.
    """

    source_type: SourceType = field(default=SourceType.ONLINE_BY_DEFAULT, metadata=wire(EnumCodec(SourceType)))
    seeds: List[str] = field(default_factory=list, metadata=wire(RepeatedCodec(STRING)))
