from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncItem


@model
class CollectionSyncValues(YandexMusicModel):
    """Класс, представляющий элементы раздела коллекции.

    Attributes:
        liked (:obj:`list` из :obj:`yandex_music.CollectionSyncItem`, optional): Понравившиеся элементы.
        disliked (:obj:`list` из :obj:`yandex_music.CollectionSyncItem`, optional): Нерекомендуемые элементы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    liked: Optional[List['CollectionSyncItem']] = None
    disliked: Optional[List['CollectionSyncItem']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.liked, self.disliked)
