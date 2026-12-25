from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover, SkeletonRelease


@model
class SkeletonInStyleTab(YandexMusicModel):
    """Класс, представляющий вкладку с альбомами в стиле исполнителя.

    Attributes:
        id (:obj:`int`, optional): Уникальный идентификатор исполнителя.
        title (:obj:`str`, optional): Заголовок.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        items (:obj:`list` из :obj:`yandex_music.SkeletonRelease`, optional): Альбомы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[int] = None
    title: Optional[str] = None
    cover: Optional['Cover'] = None
    items: Optional[List['SkeletonRelease']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.title, self.items)
