from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, MainPageAnimation, MainPageImage


@model
class MainPageCover(YandexMusicModel):
    """Класс, представляющий обложку коммуникации на главной странице.

    Attributes:
        image (:obj:`yandex_music.MainPageImage`, optional): Изображение.
        animation (:obj:`yandex_music.MainPageAnimation`, optional): Анимация.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    image: Optional['MainPageImage'] = None
    animation: Optional['MainPageAnimation'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.image, self.animation)
