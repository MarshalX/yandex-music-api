from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover


@model
class SkeletonCollectionCard(YandexMusicModel):
    """Класс, представляющий карточку коллекции в блоке скелетона.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        count (:obj:`int`, optional): Количество треков.
        playlist_uuid (:obj:`str`, optional): Уникальный идентификатор плейлиста.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        track_covers (:obj:`list` из :obj:`yandex_music.Cover`, optional): Обложки треков.
        subtitle_elements (:obj:`list` из :obj:`str`, optional): Части подзаголовка.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    count: Optional[int] = None
    playlist_uuid: Optional[str] = None
    cover: Optional['Cover'] = None
    track_covers: Optional[List['Cover']] = None
    subtitle_elements: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.playlist_uuid)
