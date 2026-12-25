"""Модель PlayVideoClipsRequest."""

from dataclasses import dataclass, field
from typing import List, Optional

from yandex_music.ynison.models.v2._codec import STRING, UINT32, RepeatedCodec, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayVideoClipsRequest(YnisonV2Message):
    """Запуск очереди видеоклипов.

    Attributes:
        queue_kind (:obj:`str`): Тип очереди: "default", "other", "search:{clipId}", "{artistId}".
        video_clip_ids (:obj:`list` из :obj:`str`): Предзагруженные идентификаторы клипов.
        initial_index (:obj:`int`, optional): Индекс клипа, с которого начать воспроизведение.
    """

    queue_kind: str = field(default='', metadata=wire(STRING))
    video_clip_ids: List[str] = field(default_factory=list, metadata=wire(RepeatedCodec(STRING)))
    initial_index: Optional[int] = field(default=None, metadata=wire(UINT32))
