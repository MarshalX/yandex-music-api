"""Модель PlayGenerativeRequest."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayGenerativeRequest(YnisonV2Message):
    """Запуск генеративного стрима.

    Attributes:
        stream_name (:obj:`str`): Название генеративного потока.
    """

    stream_name: str = field(default='', metadata=wire(STRING))
