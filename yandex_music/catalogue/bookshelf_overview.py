from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import BookshelfBlock, ClientType


@model
class BookshelfOverview(YandexMusicModel):
    """Класс, представляющий обзор книжной полки.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        blocks (:obj:`list` из :obj:`yandex_music.BookshelfBlock`, optional): Блоки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    blocks: Optional[List['BookshelfBlock']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.blocks)
