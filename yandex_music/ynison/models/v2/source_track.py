"""Модель SourceTrack."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class SourceTrack(YnisonV2Message):
    """Трек, от которого был запущен похожий трек.

    Используется как источник для рекомендованных похожих треков.

    Attributes:
        id (:obj:`str`): Идентификатор трека-источника.
        title (:obj:`str`): Название трека-источника, для отображения (например, "Похожий на <title>").
    """

    id: str = field(default='', metadata=wire(STRING))
    title: str = field(default='', metadata=wire(STRING))
