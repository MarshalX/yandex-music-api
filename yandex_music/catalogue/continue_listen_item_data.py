from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, ClientType, Playlist, Track


@model
class ContinueListenItemData(YandexMusicModel):
    """Класс, представляющий последнее прослушанное из книг и подкастов.

    Note:
        Для типа `album` заполняются `album`, `duration_total` и `duration_left`, для типа `playlist` поле `playlist`.

    Attributes:
        album (:obj:`yandex_music.Album`, optional): Альбом.
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        track (:obj:`yandex_music.Track`, optional): Трек.
        duration_total (:obj:`int`, optional): Общая длительность.
        duration_left (:obj:`int`, optional): Сколько осталось дослушать.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album: Optional['Album'] = None
    playlist: Optional['Playlist'] = None
    track: Optional['Track'] = None
    duration_total: Optional[int] = None
    duration_left: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.album, self.playlist, self.track)
