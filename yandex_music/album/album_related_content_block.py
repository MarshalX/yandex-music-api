from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, ClientType


@model
class AlbumRelatedContentBlock(YandexMusicModel):
    """Класс, представляющий блок связанных с альбомом материалов.

    Note:
        Известные значения поля ``type``: ``authors-books``, ``category-albums``, ``labels-albums``,
        ``similar-albums``.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор блока.
        type (:obj:`str`, optional): Тип блока.
        title (:obj:`str`, optional): Заголовок блока.
        albums (:obj:`list` из :obj:`yandex_music.Album`, optional): Альбомы блока.
        author_ids (:obj:`list` из :obj:`int`, optional): Идентификаторы авторов, по которым собран блок.
        category_id (:obj:`str`, optional): Идентификатор категории, по которой собран блок.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    type: Optional[str] = None
    title: Optional[str] = None
    albums: Optional[List['Album']] = None
    author_ids: Optional[List[int]] = None
    category_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.type)
