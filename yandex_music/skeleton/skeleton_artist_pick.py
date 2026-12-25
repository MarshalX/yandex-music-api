from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Artist, ClientType, Playlist


@model
class SkeletonArtistPick(YandexMusicModel):
    """Класс, представляющий блок скелетона с плейлистом, который рекомендует исполнитель.

    Note:
        Структура может отличаться от описанной.

    Attributes:
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    playlist: Optional['Playlist'] = None
    artists: Optional[List['Artist']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.playlist, self.artists)
