from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CatalogueMenuTab(YandexMusicModel):
    """Класс, представляющий вкладку меню каталога.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор вкладки.
        title (:obj:`str`, optional): Заголовок.
        type (:obj:`str`, optional): Тип вкладки.
        url (:obj:`str`, optional): Ссылка.
        url_scheme (:obj:`str`, optional): Ссылка для мобильного приложения.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    title: Optional[str] = None
    type: Optional[str] = None
    url: Optional[str] = None
    url_scheme: Optional[str] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.title)
