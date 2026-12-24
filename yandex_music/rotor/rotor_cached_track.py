from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RotorCachedTrack(YandexMusicModel):
    """Класс, представляющий трек, сохранённый на устройстве.

    Note:
        Используется в запросе рекомендаций для умного кеша.

    Attributes:
        id (:obj:`str`): Уникальный идентификатор трека.
        timestamp (:obj:`int`): Время сохранения (Unix-время в секундах).
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: str
    timestamp: int
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.timestamp)
