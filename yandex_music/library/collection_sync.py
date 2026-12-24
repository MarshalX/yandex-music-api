from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncSections


@model
class CollectionSync(YandexMusicModel):
    """Класс, представляющий результат синхронизации коллекции.

    Attributes:
        values (:obj:`yandex_music.CollectionSyncSections`, optional): Запрошенные разделы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    values: Optional['CollectionSyncSections'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.values,)
