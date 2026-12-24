from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ContinueListenItem, ContinueListenShelf


@model
class ContinueListen(YandexMusicModel):
    """Класс, представляющий блок продолжения прослушивания книг и подкастов.

    Attributes:
        bookshelf (:obj:`yandex_music.ContinueListenShelf`, optional): Книжная полка.
        new_episodes (:obj:`yandex_music.ContinueListenShelf`, optional): Новые выпуски.
        last_played (:obj:`yandex_music.ContinueListenItem`, optional): Последнее прослушанное.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    bookshelf: Optional['ContinueListenShelf'] = None
    new_episodes: Optional['ContinueListenShelf'] = None
    last_played: Optional['ContinueListenItem'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.bookshelf, self.new_episodes, self.last_played)
