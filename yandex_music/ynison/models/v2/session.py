"""Модель Session."""

from dataclasses import dataclass, field

from yandex_music.ynison.models.v2._codec import INT64, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class Session(YnisonV2Message):
    """Сессия подключения.

    Attributes:
        id (:obj:`int`):
            Сервер сгенерирует случайное значение самостоятельно. Клиент может заполнить это значение самостоятельно при
            UpdateFullState, в таком случае сервер использует переданное значение.
    """

    id: int = field(default=0, metadata=wire(INT64))
