from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapBackground, RecapButton, RecapContent, RecapMeta, RecapState, TrailerInfo


@model
class RecapSlide(YandexMusicModel):
    """Класс, представляющий слайд итогов.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор слайда.
        background (:obj:`yandex_music.RecapBackground`, optional): Фон.
        promo_logo (:obj:`str`, optional): Ссылка на логотип промо.
        button (:obj:`yandex_music.RecapButton`, optional): Кнопка.
        content (:obj:`yandex_music.RecapContent`, optional): Содержимое.
        trailer (:obj:`yandex_music.TrailerInfo`, optional): Трейлер с треками.
        stop_trailer_on_enter (:obj:`bool`, optional): Останавливать ли трейлер при открытии слайда.
        meta (:obj:`yandex_music.RecapMeta`, optional): Метаданные.
        states (:obj:`list` из :obj:`yandex_music.RecapState`, optional): Состояния.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    background: Optional['RecapBackground'] = None
    promo_logo: Optional[str] = None
    button: Optional['RecapButton'] = None
    content: Optional['RecapContent'] = None
    trailer: Optional['TrailerInfo'] = None
    stop_trailer_on_enter: Optional[bool] = None
    meta: Optional['RecapMeta'] = None
    states: Optional[List['RecapState']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.content)
