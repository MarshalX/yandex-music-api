from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WaveRoomReference(YandexMusicModel):
    """Класс, представляющий ссылку на комнату, найденную по сидам волны.

    Attributes:
        room_id (:obj:`str`, optional): Уникальный идентификатор комнаты.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    room_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.room_id,)
