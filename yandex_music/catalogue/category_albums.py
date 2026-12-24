from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CategoryAlbums(YandexMusicModel):
    """Класс, представляющий список альбомов категории.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        type_for_from (:obj:`str`, optional): Откуда начато воспроизведение.
        albums (:obj:`list` из :obj:`int`, optional): Уникальные идентификаторы альбомов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    type_for_from: Optional[str] = None
    albums: Optional[List[int]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.albums)
