from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ConcertFeedItemData


@model
class ArtistWithConcerts(YandexMusicModel):
    """Класс, представляющий ближайшие концерты артиста.

    Attributes:
        artist_id (:obj:`int`, optional): Уникальный идентификатор артиста.
        concerts (:obj:`list` из :obj:`yandex_music.ConcertFeedItemData`, optional): Концерты артиста.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artist_id: Optional[int] = None
    concerts: Optional[List['ConcertFeedItemData']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artist_id, self.concerts)
