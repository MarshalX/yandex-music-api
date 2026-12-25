from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Cover, Playlist, SkeletonPlaylistSummary, Track


@model
class SkeletonOpenPlaylist(YandexMusicModel):
    """Класс, представляющий блок скелетона с плейлистом и его треками.

    Note:
        Поле `summary` приходит только для плейлиста с лайками.

    Attributes:
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        tracks (:obj:`list` из :obj:`yandex_music.Track`, optional): Треки.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        summary (:obj:`yandex_music.SkeletonPlaylistSummary`, optional): Сводка по плейлисту.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    playlist: Optional['Playlist'] = None
    tracks: Optional[List['Track']] = None
    cover: Optional['Cover'] = None
    summary: Optional['SkeletonPlaylistSummary'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.playlist, self.tracks)
