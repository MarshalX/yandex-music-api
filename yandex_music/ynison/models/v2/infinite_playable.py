"""Модель InfinitePlayable."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.analytics_context import AnalyticsContext
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message


@dataclass
class InfinitePlayable(YnisonV2Message):
    """Бесконечная сущность (генеративка, fm-радио).

    Attributes:
        id (:obj:`str`):
            Идентификатор воспроизводимого потока. В большинстве случаев отличается от идентификатора очереди и может
            изменяться без изменения очереди.
        analytics_context (:obj:`yandex_music.ynison.models.v2.AnalyticsContext`, optional):
            Аналитический контекст воспроизведения.
    """

    id: str = field(default='', metadata=wire(STRING))
    analytics_context: Optional[AnalyticsContext] = field(default=None, metadata=wire(MessageCodec(AnalyticsContext)))
