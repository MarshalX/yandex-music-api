from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Playlist, PlaylistAvailability


@model
class SearchBestPlaylist(YandexMusicModel):
    """Класс, представляющий плейлист среди лучших результатов поиска.

    Attributes:
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        generated_playlist_type (:obj:`str`, optional): Тип умного плейлиста.
        likes_count (:obj:`int`, optional): Количество отметок "Мне нравится".
        track_count (:obj:`int`, optional): Количество треков.
        trailer (:obj:`yandex_music.PlaylistAvailability`, optional): Статус доступности трейлера.
        child_content (:obj:`bool`, optional): Детский ли контент.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    playlist: Optional['Playlist'] = None
    generated_playlist_type: Optional[str] = None
    likes_count: Optional[int] = None
    track_count: Optional[int] = None
    trailer: Optional['PlaylistAvailability'] = None
    child_content: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.playlist,
            self.generated_playlist_type,
            self.likes_count,
            self.track_count,
            self.trailer,
            self.child_content,
        )
