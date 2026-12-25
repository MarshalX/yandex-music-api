from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class LandingItemStyle(YandexMusicModel):
    """Класс, представляющий оформление элемента блока лендинга.

    Attributes:
        images_layout_type (:obj:`str`, optional): Расположение изображений.
        background_color (:obj:`str`, optional): Цвет фона.
        title_color (:obj:`str`, optional): Цвет заголовка.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    images_layout_type: Optional[str] = None
    background_color: Optional[str] = None
    title_color: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.images_layout_type, self.background_color, self.title_color)
