from typing import TYPE_CHECKING, Dict, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DynamicPageButton, JSONType


@model
class DynamicPageContent(YandexMusicModel):
    """Класс, представляющий содержимое триггера динамической страницы.

    Note:
        Состав полей зависит от якоря. Для веб-якорей приходят тексты, цвета и кнопки, для мобильных якорей приходит
        разметка DivKit в полях ``card`` и ``templates``.

        Поля ``is_modal`` и ``with_shadow`` приходят как :obj:`bool`, число или строка.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        text (:obj:`str`, optional): Текст.
        title_color (:obj:`str`, optional): Цвет заголовка.
        text_color (:obj:`str`, optional): Цвет текста.
        bg_url (:obj:`str`, optional): Ссылка на фон.
        bg_url_large (:obj:`str`, optional): Ссылка на большой фон.
        bg_color (:obj:`str`, optional): Цвет фона.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        logo_url (:obj:`str`, optional): Ссылка на логотип.
        buttons (:obj:`list` из :obj:`yandex_music.DynamicPageButton`, optional): Кнопки.
        is_modal (:obj:`bool` | :obj:`int` | :obj:`str`, optional): Показывать ли содержимое в модальном окне.
        with_shadow (:obj:`bool` | :obj:`int` | :obj:`str`, optional): Показывать ли тень.
        close_action_id (:obj:`str`, optional): Идентификатор действия при закрытии.
        disclaimer (:obj:`str`, optional): Дисклеймер.
        disclaimer_color (:obj:`str`, optional): Цвет дисклеймера.
        adv_disclaimer (:obj:`str`, optional): Рекламный дисклеймер.
        card (:obj:`dict`, optional): Карточка DivKit.
        templates (:obj:`dict`, optional): Шаблоны DivKit.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    text: Optional[str] = None
    title_color: Optional[str] = None
    text_color: Optional[str] = None
    bg_url: Optional[str] = None
    bg_url_large: Optional[str] = None
    bg_color: Optional[str] = None
    image_url: Optional[str] = None
    logo_url: Optional[str] = None
    buttons: Optional[List['DynamicPageButton']] = None
    is_modal: Optional[Union[bool, int, str]] = None
    with_shadow: Optional[Union[bool, int, str]] = None
    close_action_id: Optional[str] = None
    disclaimer: Optional[str] = None
    disclaimer_color: Optional[str] = None
    adv_disclaimer: Optional[str] = None
    card: Optional[Dict[str, 'JSONType']] = None
    templates: Optional[Dict[str, 'JSONType']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.text, self.bg_url)
