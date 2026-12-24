from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DynamicPageAction


@model
class DynamicPageButton(YandexMusicModel):
    """Класс, представляющий кнопку динамической страницы.

    Attributes:
        text (:obj:`str`, optional): Текст кнопки.
        text_color (:obj:`str`, optional): Цвет текста.
        color (:obj:`str`, optional): Цвет кнопки.
        action (:obj:`yandex_music.DynamicPageAction`, optional): Действие по нажатию.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    text: Optional[str] = None
    text_color: Optional[str] = None
    color: Optional[str] = None
    action: Optional['DynamicPageAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.text, self.action)
