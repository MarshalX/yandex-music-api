from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SimilarEntityData, WaveId


@model
class WaveBatchItem(YandexMusicModel):
    """Класс, представляющий волну, найденную по сидам.

    Attributes:
        wave_id (:obj:`yandex_music.WaveId`, optional): Идентификатор запрошенной волны.
        wave (:obj:`yandex_music.SimilarEntityData`, optional): Волна и её агент.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    wave_id: Optional['WaveId'] = None
    wave: Optional['SimilarEntityData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.wave_id, self.wave)
