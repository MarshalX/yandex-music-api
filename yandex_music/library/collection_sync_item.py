from typing import TYPE_CHECKING, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CollectionSyncItem(YandexMusicModel):
    """Класс, представляющий элемент раздела коллекции.

    Note:
        Заполнен идентификатор своего раздела. У треков это `track_id` вместе с `album_id`.

    Attributes:
        track_id (:obj:`str`, optional): Уникальный идентификатор трека.
        album_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор альбома.
        artist_id (:obj:`int`, optional): Уникальный идентификатор исполнителя.
        clip_id (:obj:`str`, optional): Уникальный идентификатор клипа.
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
        timestamp (:obj:`str`, optional): Дата и время добавления в формате ISO 8601.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_id: Optional[str] = None
    album_id: Optional[Union[str, int]] = None
    artist_id: Optional[int] = None
    clip_id: Optional[str] = None
    seeds: Optional[List[str]] = None
    timestamp: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_id, self.album_id, self.artist_id, self.clip_id, self.seeds, self.timestamp)
