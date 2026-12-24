from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ConcertFeedItem


@model
class ConcertDetails(YandexMusicModel):
    """Класс, представляющий подборку концертов.

    Attributes:
        title (:obj:`str`, optional): Заголовок подборки.
        items (:obj:`list` из :obj:`yandex_music.ConcertFeedItem`, optional): Концерты подборки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    items: Optional[List['ConcertFeedItem']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.items)
