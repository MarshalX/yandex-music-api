from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class TrackStream(YandexMusicModel):
    """Класс, представляющий позицию прослушивания трека, выпуска подкаста или главы книги.

    Attributes:
        track_id (:obj:`str`, optional): Уникальный идентификатор трека.
        position_sec (:obj:`float`, optional): Позиция прослушивания в секундах.
        track_length_sec (:obj:`float`, optional): Длительность в секундах.
        finished (:obj:`bool`, optional): Дослушан ли трек.
        timestamp (:obj:`str`, optional): Дата и время последнего изменения в формате ISO 8601.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    track_id: Optional[str] = None
    position_sec: Optional[float] = None
    track_length_sec: Optional[float] = None
    finished: Optional[bool] = None
    timestamp: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.track_id, self.position_sec, self.track_length_sec, self.finished, self.timestamp)
