from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapImage, RecapRectangle


@model
class RecapCollageImage(YandexMusicModel):
    """Класс, представляющий изображение коллажа.

    Attributes:
        rectangle (:obj:`yandex_music.RecapRectangle`, optional): Положение.
        image (:obj:`yandex_music.RecapImage`, optional): Изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    rectangle: Optional['RecapRectangle'] = None
    image: Optional['RecapImage'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.rectangle, self.image)
