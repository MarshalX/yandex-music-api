from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Playlist


@model
class InfiniteFeedEntity(YandexMusicModel):
    """Класс, представляющий содержимое ряда бесконечной ленты.

    Note:
        Известные значения поля `type`: `auto-playlist`, `playlist`.

    Attributes:
        type (:obj:`str`, optional): Тип содержимого.
        auto_playlist_type (:obj:`str`, optional): Тип умного плейлиста.
        data (:obj:`yandex_music.Playlist`, optional): Плейлист.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    auto_playlist_type: Optional[str] = None
    data: Optional['Playlist'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
