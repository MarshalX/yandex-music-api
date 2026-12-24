from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SearchBestAlbum, Track


@model
class SearchBestReleases(YandexMusicModel):
    """Класс, представляющий релизы и популярные треки среди лучших результатов поиска.

    Attributes:
        releases (:obj:`list` из :obj:`yandex_music.SearchBestAlbum`, optional): Релизы.
        has_recent_releases (:obj:`bool`, optional): Есть ли недавние релизы.
        top_tracks (:obj:`list` из :obj:`yandex_music.Track`, optional): Популярные треки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    releases: Optional[List['SearchBestAlbum']] = None
    has_recent_releases: Optional[bool] = None
    top_tracks: Optional[List['Track']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.releases, self.has_recent_releases, self.top_tracks)
