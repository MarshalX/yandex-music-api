from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PromoCardWave(YandexMusicModel):
    """Класс, представляющий волну промо карточки.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        station (:obj:`str`, optional): Уникальный идентификатор станции.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    station: Optional[str] = None
    image_url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.station)
