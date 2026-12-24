from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, ClientType, Track


@model
class BookshelfEntity(YandexMusicModel):
    """Класс, представляющий содержимое книжной полки.

    Note:
        Известные значения поля `type`: `album`, `track`.

    Attributes:
        type (:obj:`str`, optional): Тип содержимого.
        album (:obj:`yandex_music.Album`, optional): Альбом.
        track (:obj:`yandex_music.Track`, optional): Трек.
        listening_date (:obj:`str`, optional): Дата прослушивания.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    album: Optional['Album'] = None
    track: Optional['Track'] = None
    listening_date: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.album, self.track)
