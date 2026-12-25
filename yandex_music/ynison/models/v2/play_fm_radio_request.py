"""Модель PlayFmRadioRequest."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class PlayFmRadioRequest(YnisonV2Message):
    """Запуск FM-радио.

    Attributes:
        stream_slug (:obj:`str`): Идентификатор радиостанции.
    """

    stream_slug: str = field(default='', metadata=wire(STRING))
