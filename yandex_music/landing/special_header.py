from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SpecialHeaderButton, SpecialHeaderDoodle, SpecialHeaderTheme


@model
class SpecialHeader(YandexMusicModel):
    """Класс, представляющий особую шапку лендинга.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        light_theme (:obj:`yandex_music.SpecialHeaderTheme`, optional): Оформление для светлой темы.
        dark_theme (:obj:`yandex_music.SpecialHeaderTheme`, optional): Оформление для тёмной темы.
        button (:obj:`yandex_music.SpecialHeaderButton`, optional): Кнопка.
        doodle (:obj:`yandex_music.SpecialHeaderDoodle`, optional): Рисунок.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    light_theme: Optional['SpecialHeaderTheme'] = None
    dark_theme: Optional['SpecialHeaderTheme'] = None
    button: Optional['SpecialHeaderButton'] = None
    doodle: Optional['SpecialHeaderDoodle'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.button)
