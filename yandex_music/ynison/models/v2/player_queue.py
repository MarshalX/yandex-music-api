"""Модель PlayerQueue."""

from dataclasses import dataclass, field
from typing import Optional, Union

from yandex_music.ynison.models.v2._codec import first_set, wire
from yandex_music.ynison.models.v2.analytics_context import AnalyticsContext
from yandex_music.ynison.models.v2.empty_queue import EmptyQueue
from yandex_music.ynison.models.v2.fm_radio_queue import FmRadioQueue
from yandex_music.ynison.models.v2.generative_queue import GenerativeQueue
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.video_wave_queue import VideoWaveQueue
from yandex_music.ynison.models.v2.wave_queue import WaveQueue


@dataclass
class PlayerQueue(YnisonV2Message):
    """Очередь воспроизведения.

    Attributes:
        empty_queue (:obj:`yandex_music.ynison.models.v2.EmptyQueue`, optional):
            Пустая очередь. Входит в oneof ``type``.
        wave_queue (:obj:`yandex_music.ynison.models.v2.WaveQueue`, optional):
            Волновая/универсальная очередь из ``TrackPlayable``. Входит в oneof ``type``.
        generative_queue (:obj:`yandex_music.ynison.models.v2.GenerativeQueue`, optional):
            Поток нейромузыки. Входит в oneof ``type``.
        fm_radio_queue (:obj:`yandex_music.ynison.models.v2.FmRadioQueue`, optional):
            Поток ФМ-радио. Входит в oneof ``type``.
        video_wave_queue (:obj:`yandex_music.ynison.models.v2.VideoWaveQueue`, optional):
            Рекомендательная очередь видео-клипов. Входит в oneof ``type``.
        analytics_context (:obj:`yandex_music.ynison.models.v2.AnalyticsContext`, optional):
            Аналитический контекст очереди.
    """

    empty_queue: Optional[EmptyQueue] = field(default=None, metadata=wire(MessageCodec(EmptyQueue), oneof='type'))
    wave_queue: Optional[WaveQueue] = field(default=None, metadata=wire(MessageCodec(WaveQueue), oneof='type'))
    generative_queue: Optional[GenerativeQueue] = field(
        default=None, metadata=wire(MessageCodec(GenerativeQueue), oneof='type')
    )
    fm_radio_queue: Optional[FmRadioQueue] = field(
        default=None, metadata=wire(MessageCodec(FmRadioQueue), oneof='type')
    )
    video_wave_queue: Optional[VideoWaveQueue] = field(
        default=None, metadata=wire(MessageCodec(VideoWaveQueue), oneof='type')
    )
    analytics_context: Optional[AnalyticsContext] = field(default=None, metadata=wire(MessageCodec(AnalyticsContext)))

    @property
    def type(self) -> Optional[Union[EmptyQueue, WaveQueue, GenerativeQueue, FmRadioQueue, VideoWaveQueue]]:
        """Заполненное поле из oneof ``type``.

        Очереди не имеют универсального идентификатора. Вместо этого каждая очередь сама решает, что будет её
        идентифицировать (см. ``PlayerQueue.type``).

        Returns:
            Значение поля или :obj:`None`, если ни одно не заполнено.
        """
        return first_set(
            self.empty_queue, self.wave_queue, self.generative_queue, self.fm_radio_queue, self.video_wave_queue
        )
