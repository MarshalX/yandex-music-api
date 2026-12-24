from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncInfo, CollectionSyncItem, CollectionSyncPlaylistId


@model
class CollectionSyncPlaylist(YandexMusicModel):
    """Класс, представляющий плейлист из коллекции.

    Attributes:
        composite_data (:obj:`yandex_music.CollectionSyncPlaylistId`, optional): Составной идентификатор плейлиста.
        info (:obj:`yandex_music.CollectionSyncInfo`, optional): Состояние плейлиста на сервере.
        values (:obj:`list` из :obj:`yandex_music.CollectionSyncItem`, optional): Треки плейлиста. Только у собственных
            плейлистов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    composite_data: Optional['CollectionSyncPlaylistId'] = None
    info: Optional['CollectionSyncInfo'] = None
    values: Optional[List['CollectionSyncItem']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.composite_data, self.info, self.values)
