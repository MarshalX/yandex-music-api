from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ArtistWithConcerts, ClientType


@model
class ArtistsWithConcerts(YandexMusicModel):
    """Класс, представляющий ближайшие концерты нескольких артистов.

    Attributes:
        items (:obj:`list` из :obj:`yandex_music.ArtistWithConcerts`, optional): Концерты по артистам.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    items: Optional[List['ArtistWithConcerts']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.items,)
