from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Artist, ChartPosition, ClientType


@model
class PersonalTopArtist(YandexMusicModel):
    """Класс, представляющий исполнителя в личном топе.

    Attributes:
        artist (:obj:`yandex_music.Artist`, optional): Исполнитель.
        listen_time_seconds (:obj:`int`, optional): Время прослушивания в секундах.
        top (:obj:`yandex_music.ChartPosition`, optional): Позиция в топе.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artist: Optional['Artist'] = None
    listen_time_seconds: Optional[int] = None
    top: Optional['ChartPosition'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artist, self.listen_time_seconds)
