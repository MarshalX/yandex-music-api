from typing import TYPE_CHECKING, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CollectionSyncPlaylistId(YandexMusicModel):
    """Класс, представляющий составной идентификатор плейлиста.

    Attributes:
        uid (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор владельца плейлиста.
        kind (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор плейлиста у владельца.
        timestamp (:obj:`str`, optional): Дата и время добавления в формате ISO 8601.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    uid: Optional[Union[str, int]] = None
    kind: Optional[Union[str, int]] = None
    timestamp: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.uid, self.kind, self.timestamp)
