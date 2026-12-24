from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Artist, ClientType


@model
class FeedWizardArtists(YandexMusicModel):
    """Класс, представляющий исполнителей жанра для выбора любимых.

    Attributes:
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        liked_artists (:obj:`list` из :obj:`str` | :obj:`int`, optional): Уникальные идентификаторы
            выбранных исполнителей.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artists: Optional[List['Artist']] = None
    liked_artists: Optional[List[Union[str, int]]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artists, self.liked_artists)
