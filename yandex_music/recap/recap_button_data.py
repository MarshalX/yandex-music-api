from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonViewAllAction


@model
class RecapButtonData(YandexMusicModel):
    """Класс, представляющий данные кнопки слайда итогов.

    Attributes:
        title (:obj:`str`, optional): Текст кнопки.
        message (:obj:`str`, optional): Сообщение для отправки.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        bg_color (:obj:`str`, optional): Цвет фона.
        title_color (:obj:`str`, optional): Цвет текста кнопки.
        button_color (:obj:`str`, optional): Цвет кнопки.
        text_color (:obj:`str`, optional): Цвет текста.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    message: Optional[str] = None
    action: Optional['SkeletonViewAllAction'] = None
    bg_color: Optional[str] = None
    title_color: Optional[str] = None
    button_color: Optional[str] = None
    text_color: Optional[str] = None
    image_url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.action)
