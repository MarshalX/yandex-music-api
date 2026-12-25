"""Модель Playlist."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class Playlist(YnisonV2Message):
    """Плейлист.

    Attributes:
        id (:obj:`str`): Идентификатор плейлиста.
        filter (:obj:`str`, optional):
            Идентификатор фильтра для плейлиста. Используется для сценариев, когда происходит воспроизведение не всех
            треков плейлиста, а отфильтрованного списка. Если запущены все треки плейлиста, то filter = null, иначе
            filter = filter_id откуда были запущены треки. Если клиент не умеет читать это поле, то он пойдет по пути,
            когда filter == null.
    """

    id: str = field(default='', metadata=wire(STRING))
    filter: Optional[str] = field(default=None, metadata=wire(STRING))
