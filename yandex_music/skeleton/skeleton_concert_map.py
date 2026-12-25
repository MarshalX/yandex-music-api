from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SkeletonConcertMap(YandexMusicModel):
    """Класс, представляющий карту с местом концерта.

    Attributes:
        image_url (:obj:`str`, optional): Ссылка на изображение карты.
        url (:obj:`str`, optional): Ссылка на карту.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    image_url: Optional[str] = None
    url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.image_url, self.url)
