from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncError, CollectionSyncInfo, CollectionSyncValues


@model
class CollectionSyncSection(YandexMusicModel):
    """Класс, представляющий раздел коллекции.

    Attributes:
        info (:obj:`yandex_music.CollectionSyncInfo`, optional): Состояние раздела на сервере.
        values (:obj:`yandex_music.CollectionSyncValues`, optional): Все элементы раздела. Отсутствуют, если переданная
            ревизия актуальна.
        error (:obj:`yandex_music.CollectionSyncError`, optional): Ошибка синхронизации раздела.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    info: Optional['CollectionSyncInfo'] = None
    values: Optional['CollectionSyncValues'] = None
    error: Optional['CollectionSyncError'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.info, self.values, self.error)
