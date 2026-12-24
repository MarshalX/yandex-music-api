from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncPlaylist


@model
class CollectionSyncPlaylistsValues(YandexMusicModel):
    """Класс, представляющий плейлисты из раздела коллекции.

    Attributes:
        liked (:obj:`list` из :obj:`yandex_music.CollectionSyncPlaylist`, optional): Понравившиеся плейлисты.
        playlists (:obj:`list` из :obj:`yandex_music.CollectionSyncPlaylist`, optional): Собственные плейлисты.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    liked: Optional[List['CollectionSyncPlaylist']] = None
    playlists: Optional[List['CollectionSyncPlaylist']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.liked, self.playlists)
