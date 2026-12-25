"""Модель FallbackPlayableMeta."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class FallbackPlayableMeta(YnisonV2Message):
    """Fallback-метаданные для пассивных устройств.

    Нужны, чтобы пассивным клиентам было что отобразить в пульте.

    Attributes:
        title (:obj:`str`): Заголовок.
        cover_url (:obj:`str`, optional): Ссылка на обложку.
    """

    title: str = field(default='', metadata=wire(STRING))
    cover_url: Optional[str] = field(default=None, metadata=wire(STRING))
