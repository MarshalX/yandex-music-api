from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, UpcomingAlbum


@model
class CollectionSyncPresavesValues(YandexMusicModel):
    """Класс, представляющий предсохранённые альбомы из раздела коллекции.

    Attributes:
        presaved_albums (:obj:`list` из :obj:`yandex_music.UpcomingAlbum`, optional): Предсохранённые альбомы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    presaved_albums: Optional[List['UpcomingAlbum']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.presaved_albums,)
