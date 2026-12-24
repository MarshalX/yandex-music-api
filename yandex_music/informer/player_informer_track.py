from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PlayerInformerTrack(YandexMusicModel):
    """Класс, представляющий трек для запроса информеров плеера.

    Attributes:
        track_id (:obj:`str`, optional): Уникальный идентификатор трека.
        artist_ids (:obj:`list` из :obj:`str`, optional): Уникальные идентификаторы исполнителей.
        album_id (:obj:`str`, optional): Уникальный идентификатор альбома.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_id: Optional[str] = None
    artist_ids: Optional[List[str]] = None
    album_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_id, self.artist_ids, self.album_id)
