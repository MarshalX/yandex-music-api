"""Модель VideoWaveQueue."""

from dataclasses import dataclass, field
from typing import List

from yandex_music.ynison.models.v2._codec import STRING, UINT32, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.video_clip_playable import VideoClipPlayable
from yandex_music.ynison.models.v2.video_clip_source_with_key import VideoClipSourceWithKey


@dataclass
class VideoWaveQueue(YnisonV2Message):
    """Рекомендательная очередь видео-клипов.

    Attributes:
        current_playable_index (:obj:`int`):
            Индекс текущего клипа в ``playable_list``. Всегда относится к исходному, нешафленному порядку списка.
        id (:obj:`str`):
            Идентификатор очереди, произвольная строка. Например "default", "other", "search:${clipId}", "${albumId}".
        playable_list (:obj:`list` из :obj:`yandex_music.ynison.models.v2.VideoClipPlayable`):
            Клипы в исходном, нешафленном порядке.
        video_clip_sources (:obj:`list` из :obj:`yandex_music.ynison.models.v2.VideoClipSourceWithKey`):
            Таблица источников клипов, уменьшающая объём состояния. ``VideoClipPlayable.video_clip_source_key``
            ссылается на ключ этой таблицы. Ключи могут изменяться между snapshot-ами, но в пределах одного snapshot
            должны быть уникальными и согласованными со ссылками из playable.
    """

    current_playable_index: int = field(default=0, metadata=wire(UINT32))
    id: str = field(default='', metadata=wire(STRING))
    playable_list: List[VideoClipPlayable] = field(
        default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(VideoClipPlayable)))
    )
    video_clip_sources: List[VideoClipSourceWithKey] = field(
        default_factory=list, metadata=wire(RepeatedCodec(MessageCodec(VideoClipSourceWithKey)))
    )
