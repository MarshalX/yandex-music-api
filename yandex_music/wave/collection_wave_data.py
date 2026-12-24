from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Wave, WaveAgent, WaveRoom


@model
class CollectionWaveData(YandexMusicModel):
    """Класс, представляющий данные волны в коллекции.

    Note:
        Для понравившейся волны заполняются `wave` и `agent`, для комнаты заполняется `room`.

    Attributes:
        wave (:obj:`yandex_music.Wave`, optional): Волна.
        agent (:obj:`yandex_music.WaveAgent`, optional): Агент волны.
        room (:obj:`yandex_music.WaveRoom`, optional): Комната.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    wave: Optional['Wave'] = None
    agent: Optional['WaveAgent'] = None
    room: Optional['WaveRoom'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.wave, self.agent, self.room)
