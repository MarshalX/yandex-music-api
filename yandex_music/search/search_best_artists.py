from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Artist, ClientType


@model
class SearchBestArtists(YandexMusicModel):
    """Класс, представляющий похожих исполнителей среди лучших результатов поиска.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    artists: Optional[List['Artist']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.artists)
