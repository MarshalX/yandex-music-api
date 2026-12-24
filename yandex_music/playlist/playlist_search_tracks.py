from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PlaylistSearchTracks(YandexMusicModel):
    """Класс, представляющий результат поиска треков внутри плейлиста.

    Attributes:
        playlist_track_ids (:obj:`list` из :obj:`str`, optional): Идентификаторы найденных треков плейлиста.
        suggested_track_ids (:obj:`list` из :obj:`str`, optional): Идентификаторы треков, предложенных для добавления в
            плейлист.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    playlist_track_ids: Optional[List[str]] = None
    suggested_track_ids: Optional[List[str]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.playlist_track_ids, self.suggested_track_ids)
