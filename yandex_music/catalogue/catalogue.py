from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import CatalogueBlock, ClientType


@model
class Catalogue(YandexMusicModel):
    """Класс, представляющий каталог или его категорию.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        blocks (:obj:`list` из :obj:`yandex_music.CatalogueBlock`, optional): Блоки.
        rup_enabled (:obj:`bool`, optional): Включена ли настройка волны.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    blocks: Optional[List['CatalogueBlock']] = None
    rup_enabled: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.blocks)
