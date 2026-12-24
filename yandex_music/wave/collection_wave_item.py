from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, CollectionWaveData


@model
class CollectionWaveItem(YandexMusicModel):
    """Класс, представляющий элемент списка волн в коллекции.

    Note:
        Известные значения поля `type`: `liked_wave_item`, `wave_room_item`.

    Attributes:
        type (:obj:`str`, optional): Тип элемента.
        data (:obj:`yandex_music.CollectionWaveData`, optional): Данные элемента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['CollectionWaveData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
