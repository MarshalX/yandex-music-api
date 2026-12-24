from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CatalogueWidget(YandexMusicModel):
    """Класс, представляющий виджет приложения в каталоге.

    Attributes:
        type (:obj:`str`, optional): Тип виджета.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        text (:obj:`str`, optional): Текст.
        image_path (:obj:`str`, optional): Путь к изображению.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    text: Optional[str] = None
    image_path: Optional[str] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.title)
