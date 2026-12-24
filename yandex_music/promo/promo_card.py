from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PromoCardButton, PromoCardWave


@model
class PromoCard(YandexMusicModel):
    """Класс, представляющий промо карточку.

    Note:
        Известные значения поля `cover_type`: `round`.

    Attributes:
        cover_type (:obj:`str`, optional): Форма обложки.
        background_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        background_image_description (:obj:`str`, optional): Описание фонового изображения.
        button_accent_color (:obj:`str`, optional): Цвет кнопки.
        custom_wave (:obj:`yandex_music.PromoCardWave`, optional): Волна.
        action_button (:obj:`yandex_music.PromoCardButton`, optional): Кнопка.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    cover_type: Optional[str] = None
    background_image_url: Optional[str] = None
    background_image_description: Optional[str] = None
    button_accent_color: Optional[str] = None
    custom_wave: Optional['PromoCardWave'] = None
    action_button: Optional['PromoCardButton'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.background_image_url, self.cover_type)
