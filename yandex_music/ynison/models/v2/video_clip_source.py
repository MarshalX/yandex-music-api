"""Модель VideoClipSource."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import EnumCodec, wire
from yandex_music.ynison.models.v2.analytics_context import AnalyticsContext
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.recommendation_type import RecommendationType


@dataclass
class VideoClipSource(YnisonV2Message):
    """Источник попадания видеоклипа в очередь.

    Attributes:
        recommendation_type (:obj:`yandex_music.ynison.models.v2.RecommendationType`):
            Способ попадания видеоклипа в очередь. Используется для аналитики.
        analytics_context (:obj:`yandex_music.ynison.models.v2.AnalyticsContext`, optional):
            Аналитический контекст воспроизведения.
    """

    recommendation_type: RecommendationType = field(
        default=RecommendationType.UNSPECIFIED, metadata=wire(EnumCodec(RecommendationType))
    )
    analytics_context: Optional[AnalyticsContext] = field(default=None, metadata=wire(MessageCodec(AnalyticsContext)))
