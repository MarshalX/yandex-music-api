from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncPlaylists, CollectionSyncPresaves, CollectionSyncSection


@model
class CollectionSyncSections(YandexMusicModel):
    """Класс, представляющий запрошенные разделы коллекции.

    Attributes:
        liked_tracks (:obj:`yandex_music.CollectionSyncSection`, optional): Треки с отметками.
        liked_albums (:obj:`yandex_music.CollectionSyncSection`, optional): Альбомы с отметками.
        liked_artists (:obj:`yandex_music.CollectionSyncSection`, optional): Исполнители с отметками.
        liked_clips (:obj:`yandex_music.CollectionSyncSection`, optional): Клипы с отметками.
        liked_waves (:obj:`yandex_music.CollectionSyncSection`, optional): Волны с отметками.
        liked_playlists (:obj:`yandex_music.CollectionSyncPlaylists`, optional): Понравившиеся плейлисты.
        own_playlists (:obj:`yandex_music.CollectionSyncPlaylists`, optional): Собственные плейлисты.
        presaved_albums (:obj:`yandex_music.CollectionSyncPresaves`, optional): Предсохранённые альбомы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    liked_tracks: Optional['CollectionSyncSection'] = None
    liked_albums: Optional['CollectionSyncSection'] = None
    liked_artists: Optional['CollectionSyncSection'] = None
    liked_clips: Optional['CollectionSyncSection'] = None
    liked_waves: Optional['CollectionSyncSection'] = None
    liked_playlists: Optional['CollectionSyncPlaylists'] = None
    own_playlists: Optional['CollectionSyncPlaylists'] = None
    presaved_albums: Optional['CollectionSyncPresaves'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.liked_tracks,
            self.liked_albums,
            self.liked_artists,
            self.liked_clips,
            self.liked_waves,
            self.liked_playlists,
            self.own_playlists,
            self.presaved_albums,
        )
