from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class TrackAvailability(YandexMusicModel):
    """Класс, представляющий доступность трека.

    Attributes:
        track_id (:obj:`str`, optional): Уникальный идентификатор трека.
        available (:obj:`bool`, optional): Доступен ли трек.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_id: Optional[str] = None
    available: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_id, self.available)
