from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonSpecialTheme, SkeletonViewAllAction


@model
class SkeletonSpecial(YandexMusicModel):
    """Класс, представляющий специальный блок скелетона.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор блока.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        button_title (:obj:`str`, optional): Текст кнопки.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        align (:obj:`str`, optional): Выравнивание.
        adv_disclaimer (:obj:`str`, optional): Рекламный дисклеймер.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        light_theme (:obj:`yandex_music.SkeletonSpecialTheme`, optional): Оформление для светлой темы.
        dark_theme (:obj:`yandex_music.SkeletonSpecialTheme`, optional): Оформление для тёмной темы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    button_title: Optional[str] = None
    image_url: Optional[str] = None
    align: Optional[str] = None
    adv_disclaimer: Optional[str] = None
    action: Optional['SkeletonViewAllAction'] = None
    light_theme: Optional['SkeletonSpecialTheme'] = None
    dark_theme: Optional['SkeletonSpecialTheme'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id,)
