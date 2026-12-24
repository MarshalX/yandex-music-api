from typing import TYPE_CHECKING, Dict, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class LibraryIds(YandexMusicModel):
    """Класс, представляющий идентификаторы всего, что есть в коллекции пользователя.

    Note:
        Ключи словарей это идентификаторы, значения это отметки.

    Attributes:
        default_library (:obj:`dict`, optional): Треки с отметками. Значение `1` у понравившихся, `-1` у
            нерекомендуемых.
        library (:obj:`dict`, optional): Треки из плейлистов пользователя.
        artists (:obj:`dict`, optional): Исполнители.
        albums (:obj:`dict`, optional): Альбомы.
        playlists (:obj:`dict`, optional): Плейлисты. Идентификаторы вида `uid:kind`.
        users (:obj:`dict`, optional): Пользователи.
        genres (:obj:`dict`, optional): Жанры.
        labels (:obj:`dict`, optional): Лейблы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    default_library: Optional[Dict[str, int]] = None
    library: Optional[Dict[str, int]] = None
    artists: Optional[Dict[str, int]] = None
    albums: Optional[Dict[str, int]] = None
    playlists: Optional[Dict[str, int]] = None
    users: Optional[Dict[str, int]] = None
    genres: Optional[Dict[str, int]] = None
    labels: Optional[Dict[str, int]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = tuple(
            None if ids is None else frozenset(ids.items())
            for ids in (
                self.default_library,
                self.library,
                self.artists,
                self.albums,
                self.playlists,
                self.users,
                self.genres,
                self.labels,
            )
        )
