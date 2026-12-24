from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SpecialHeaderTheme(YandexMusicModel):
    """Класс, представляющий оформление особой шапки лендинга.

    Attributes:
        bg_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        animation_url (:obj:`str`, optional): Ссылка на анимацию.
        button_color (:obj:`str`, optional): Цвет кнопки.
        button_title_color (:obj:`str`, optional): Цвет текста кнопки.
        text_color (:obj:`str`, optional): Цвет текста.
        title_color (:obj:`str`, optional): Цвет заголовка.
        doodle_image_url (:obj:`str`, optional): Ссылка на изображение рисунка.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    bg_image_url: Optional[str] = None
    animation_url: Optional[str] = None
    button_color: Optional[str] = None
    button_title_color: Optional[str] = None
    text_color: Optional[str] = None
    title_color: Optional[str] = None
    doodle_image_url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.bg_image_url, self.button_color)
