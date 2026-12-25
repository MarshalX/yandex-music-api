from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SkeletonSpecialTheme(YandexMusicModel):
    """Класс, представляющий оформление специального блока скелетона.

    Attributes:
        bg_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        text_color (:obj:`str`, optional): Цвет текста.
        button_color (:obj:`str`, optional): Цвет кнопки.
        button_text_color (:obj:`str`, optional): Цвет текста кнопки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    bg_image_url: Optional[str] = None
    image_url: Optional[str] = None
    text_color: Optional[str] = None
    button_color: Optional[str] = None
    button_text_color: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.bg_image_url, self.image_url, self.text_color, self.button_color, self.button_text_color)
