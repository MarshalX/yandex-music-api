from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CataloguePromotion(YandexMusicModel):
    """Класс, представляющий промо в каталоге.

    Attributes:
        promo_id (:obj:`str`, optional): Уникальный идентификатор промо.
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        heading (:obj:`str`, optional): Надпись над заголовком.
        url (:obj:`str`, optional): Ссылка.
        url_scheme (:obj:`str`, optional): Ссылка для мобильного приложения.
        image (:obj:`str`, optional): Ссылка на изображение.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    promo_id: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    heading: Optional[str] = None
    url: Optional[str] = None
    url_scheme: Optional[str] = None
    image: Optional[str] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.promo_id, self.title)
