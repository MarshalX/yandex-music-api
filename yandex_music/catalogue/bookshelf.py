from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import BookshelfEntity, ClientType, Pager


@model
class Bookshelf(YandexMusicModel):
    """Класс, представляющий книжную полку.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        type_for_from (:obj:`str`, optional): Откуда начато воспроизведение.
        entities (:obj:`list` из :obj:`yandex_music.BookshelfEntity`, optional): Содержимое.
        pager (:obj:`yandex_music.Pager`, optional): Пагинатор.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    type_for_from: Optional[str] = None
    entities: Optional[List['BookshelfEntity']] = None
    pager: Optional['Pager'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.entities)
