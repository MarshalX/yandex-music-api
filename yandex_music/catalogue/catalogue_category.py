from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CatalogueCategory(YandexMusicModel):
    """Класс, представляющий категорию каталога.

    Note:
        Поле `category_id` передаётся в методы получения категории.

    Attributes:
        category_id (:obj:`str`, optional): Уникальный идентификатор категории.
        title (:obj:`str`, optional): Заголовок.
        url (:obj:`str`, optional): Ссылка.
        url_scheme (:obj:`str`, optional): Ссылка для мобильного приложения.
        text_color (:obj:`str`, optional): Цвет текста.
        text_background_color (:obj:`str`, optional): Цвет подложки текста.
        background_image_uri (:obj:`str`, optional): Ссылка на фоновое изображение.
        has_background_image_text (:obj:`bool`, optional): Есть ли текст на фоновом изображении.
        voice_title (:obj:`str`, optional): Заголовок для озвучивания.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    category_id: Optional[str] = None
    title: Optional[str] = None
    url: Optional[str] = None
    url_scheme: Optional[str] = None
    text_color: Optional[str] = None
    text_background_color: Optional[str] = None
    background_image_uri: Optional[str] = None
    has_background_image_text: Optional[bool] = None
    voice_title: Optional[str] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.category_id, self.title)
