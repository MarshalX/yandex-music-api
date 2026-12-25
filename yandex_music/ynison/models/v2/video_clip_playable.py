"""Модель VideoClipPlayable."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, UINT32, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class VideoClipPlayable(YnisonV2Message):
    """Видеоклип.

    Attributes:
        clip_id (:obj:`str`): Идентификатор клипа.
        video_clip_source_key (:obj:`int`): Ключ источника из VideoWaveQueue.video_clip_sources.
    """

    clip_id: str = field(default='', metadata=wire(STRING))
    video_clip_source_key: int = field(default=0, metadata=wire(UINT32))
