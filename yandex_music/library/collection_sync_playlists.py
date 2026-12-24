from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncError, CollectionSyncPlaylistsValues


@model
class CollectionSyncPlaylists(YandexMusicModel):
    """Класс, представляющий раздел коллекции с плейлистами.

    Attributes:
        values (:obj:`yandex_music.CollectionSyncPlaylistsValues`, optional): Плейлисты раздела.
        error (:obj:`yandex_music.CollectionSyncError`, optional): Ошибка синхронизации раздела.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    values: Optional['CollectionSyncPlaylistsValues'] = None
    error: Optional['CollectionSyncError'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.values, self.error)
