from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WaveId


@model
class WaveBatchError(YandexMusicModel):
    """Класс, представляющий ошибку получения волны по сидам.

    Note:
        Известные значения поля `error`: `INVALID_SEEDS`.

    Attributes:
        wave_id (:obj:`yandex_music.WaveId`, optional): Идентификатор запрошенной волны.
        error (:obj:`str`, optional): Код ошибки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    wave_id: Optional['WaveId'] = None
    error: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.wave_id, self.error)
