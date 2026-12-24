from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Concert


@model
class PlayerInformerConcert(YandexMusicModel):
    """Класс, представляющий данные информера о концерте.

    Attributes:
        concert (:obj:`yandex_music.Concert`, optional): Концерт.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    concert: Optional['Concert'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.concert,)
