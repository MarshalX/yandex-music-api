"""Модель TrackSource."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import first_set, wire
from yandex_music.ynison.models.v2.analytics_context import AnalyticsContext
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.phonoteka_source import PhonotekaSource
from yandex_music.ynison.models.v2.wave_source import WaveSource


@dataclass
class TrackSource(YnisonV2Message):
    """Источник попадания трека в волновую очередь.

    Attributes:
        wave_source (:obj:`yandex_music.ynison.models.v2.WaveSource`, optional):
            Определяет волновой источник попадания трека в очередь. Входит в oneof ``track_source``.
        phonoteka_source (:obj:`yandex_music.ynison.models.v2.PhonotekaSource`, optional):
            Фонотечный источник попадания трека в очередь. Входит в oneof ``track_source``.
        analytics_context (:obj:`yandex_music.ynison.models.v2.AnalyticsContext`, optional):
            Аналитический контекст воспроизведения.
    """

    wave_source: Optional[WaveSource] = field(
        default=None, metadata=wire(MessageCodec(WaveSource), oneof='track_source')
    )
    phonoteka_source: Optional[PhonotekaSource] = field(
        default=None, metadata=wire(MessageCodec(PhonotekaSource), oneof='track_source')
    )
    analytics_context: Optional[AnalyticsContext] = field(default=None, metadata=wire(MessageCodec(AnalyticsContext)))

    @property
    def track_source(self) -> Optional[Union[WaveSource, PhonotekaSource]]:
        """Заполненное поле из oneof ``track_source``.

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(self.wave_source, self.phonoteka_source)
