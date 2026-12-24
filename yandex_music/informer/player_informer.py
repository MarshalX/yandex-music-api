from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PlayerInformerConcert, PlayerInformerData, PlayerInformerDonation


@model
class PlayerInformer(YandexMusicModel):
    """Класс, представляющий информер плеера.

    Note:
        Известные значения поля `type`: `common`, `concert`, `donation`. От типа зависит, какое из полей с данными
        заполнено.

    Attributes:
        type (:obj:`str`, optional): Тип информера.
        informer_data (:obj:`yandex_music.PlayerInformerData`, optional): Данные обычного информера.
        concert_data (:obj:`yandex_music.PlayerInformerConcert`, optional): Данные информера о концерте.
        donation_data (:obj:`yandex_music.PlayerInformerDonation`, optional): Данные информера о сборе.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    informer_data: Optional['PlayerInformerData'] = None
    concert_data: Optional['PlayerInformerConcert'] = None
    donation_data: Optional['PlayerInformerDonation'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.informer_data, self.concert_data, self.donation_data)
