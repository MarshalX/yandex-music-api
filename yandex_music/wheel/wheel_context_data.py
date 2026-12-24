from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WheelContextData(YandexMusicModel):
    """Класс, представляющий данные контекста колеса.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор альбома или исполнителя.
        playlist_uuid (:obj:`str`, optional): Уникальный идентификатор плейлиста.
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    playlist_uuid: Optional[str] = None
    seeds: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.playlist_uuid, self.seeds)
