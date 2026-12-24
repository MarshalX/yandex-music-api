from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover, SkeletonViewAllAction


@model
class ContinueListenShelf(YandexMusicModel):
    """Класс, представляющий карточку раздела книг и подкастов.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        book_count (:obj:`int`, optional): Количество книг.
        podcast_count (:obj:`int`, optional): Количество подкастов.
        track_count (:obj:`int`, optional): Количество новых выпусков.
        covers (:obj:`list` из :obj:`yandex_music.Cover`, optional): Обложки.
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    book_count: Optional[int] = None
    podcast_count: Optional[int] = None
    track_count: Optional[int] = None
    covers: Optional[List['Cover']] = None
    action: Optional['SkeletonViewAllAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.action)
