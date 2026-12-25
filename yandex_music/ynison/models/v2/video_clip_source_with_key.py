"""Модель VideoClipSourceWithKey."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import UINT32, wire
from yandex_music.ynison.models.v2.message import MessageCodec, YnisonV2Message
from yandex_music.ynison.models.v2.video_clip_source import VideoClipSource


@dataclass
class VideoClipSourceWithKey(YnisonV2Message):
    """Источник клипов с ключом.

    Attributes:
        key (:obj:`int`): Ключ источника. Должен быть уникальным в пределах текущего snapshot.
        video_clip_source (:obj:`yandex_music.ynison.models.v2.VideoClipSource`, optional):
            Источник клипов, ссылающихся на ``key``.
    """

    key: int = field(default=0, metadata=wire(UINT32))
    video_clip_source: Optional[VideoClipSource] = field(default=None, metadata=wire(MessageCodec(VideoClipSource)))
