from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, LandingItem


@model
class SkeletonCollection(YandexMusicModel):
    """Класс, представляющий блок скелетона с элементами коллекции.

    Note:
        Заполняется только список, соответствующий блоку, остальные списки пустые.
        Структура поля `liked_albums` может отличаться от описанной.

    Attributes:
        liked_albums (:obj:`list` из :obj:`yandex_music.LandingItem`, optional): Альбомы с отметкой «Мне нравится».
        liked_artists (:obj:`list` из :obj:`yandex_music.LandingItem`, optional): Исполнители с отметкой «Мне нравится».
        liked_playlists (:obj:`list` из :obj:`yandex_music.LandingItem`, optional): Плейлисты с отметкой «Мне нравится».
        created_playlists (:obj:`list` из :obj:`yandex_music.LandingItem`, optional): Созданные плейлисты.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    liked_albums: Optional[List['LandingItem']] = None
    liked_artists: Optional[List['LandingItem']] = None
    liked_playlists: Optional[List['LandingItem']] = None
    created_playlists: Optional[List['LandingItem']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.liked_albums, self.liked_artists, self.liked_playlists, self.created_playlists)
