from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Artist, ArtistTrailerStatus, ClientType


@model
class SimilarArtistData(YandexMusicModel):
    """Класс, представляющий данные элемента блока похожих артистов.

    Attributes:
        artist (:obj:`yandex_music.Artist`, optional): Артист.
        trailer (:obj:`yandex_music.ArtistTrailerStatus`, optional): Доступность трейлера.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    artist: Optional['Artist'] = None
    trailer: Optional['ArtistTrailerStatus'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.artist,)
