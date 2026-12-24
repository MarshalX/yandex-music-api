from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionSyncChecksum


@model
class CollectionSyncInfo(YandexMusicModel):
    """Класс, представляющий состояние раздела коллекции на сервере.

    Attributes:
        revision (:obj:`int`, optional): Ревизия раздела.
        snapshot (:obj:`int`, optional): Снимок содержимого. Только у плейлистов.
        checksum (:obj:`yandex_music.CollectionSyncChecksum`, optional): Контрольные суммы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    revision: Optional[int] = None
    snapshot: Optional[int] = None
    checksum: Optional['CollectionSyncChecksum'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.revision, self.snapshot, self.checksum)
