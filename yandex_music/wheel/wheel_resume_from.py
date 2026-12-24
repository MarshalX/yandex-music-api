from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WheelResumeFrom(YandexMusicModel):
    """Класс, представляющий место продолжения прослушивания.

    Attributes:
        track_id (:obj:`str`, optional): Уникальный идентификатор трека.
        start_position_sec (:obj:`float`, optional): Позиция в секундах.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_id: Optional[str] = None
    start_position_sec: Optional[float] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_id, self.start_position_sec)
