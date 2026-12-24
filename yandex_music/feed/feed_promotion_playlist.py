from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Playlist


@model
class FeedPromotionPlaylist(YandexMusicModel):
    """Класс, представляющий плейлист в промо.

    Attributes:
        playlist (:obj:`yandex_music.Playlist`, optional): Плейлист.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    playlist: Optional['Playlist'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.playlist,)
