from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CatalogueMenuItem(YandexMusicModel):
    """Класс, представляющий пункт меню каталога.

    Note:
        Используется для сущностей типов `my-bookshelf`, `new-episodes`, `menu-item-album` и `menu-item-playlist`.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        covers (:obj:`list` из :obj:`str`, optional): Ссылки на обложки.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    covers: Optional[List[str]] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.block_entity_data_id)
