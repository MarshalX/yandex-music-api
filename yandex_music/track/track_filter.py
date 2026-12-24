from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class TrackFilter(YandexMusicModel):
    """Класс, представляющий фильтр треков.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор фильтра.
        name (:obj:`str`, optional): Название.
        tracks (:obj:`list` из :obj:`str`, optional): Уникальные идентификаторы подходящих треков.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    name: Optional[str] = None
    tracks: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.name)
