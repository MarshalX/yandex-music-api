from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import BookshelfEntity, ClientType


@model
class BookshelfBlock(YandexMusicModel):
    """Класс, представляющий блок обзора книжной полки.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор блока.
        title (:obj:`str`, optional): Заголовок.
        type (:obj:`str`, optional): Тип блока.
        type_for_from (:obj:`str`, optional): Откуда начато воспроизведение.
        view_all_url (:obj:`str`, optional): Ссылка на полный список.
        view_all_url_scheme (:obj:`str`, optional): Ссылка на полный список для мобильного приложения.
        entities (:obj:`list` из :obj:`yandex_music.BookshelfEntity`, optional): Содержимое блока.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    title: Optional[str] = None
    type: Optional[str] = None
    type_for_from: Optional[str] = None
    view_all_url: Optional[str] = None
    view_all_url_scheme: Optional[str] = None
    entities: Optional[List['BookshelfEntity']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type, self.title)
