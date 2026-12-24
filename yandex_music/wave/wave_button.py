from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WaveAgent, WaveColors


@model
class WaveButton(YandexMusicModel):
    """Класс, представляющий кнопку запуска волны.

    Attributes:
        title (:obj:`str`, optional): Название.
        header (:obj:`str`, optional): Заголовок.
        animation_url (:obj:`str`, optional): Ссылка на анимацию.
        background_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        station_id (:obj:`str`, optional): Идентификатор станции (например, `personal:collection`).
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
        colors (:obj:`yandex_music.WaveColors`, optional): Цвета кнопки.
        agent (:obj:`yandex_music.WaveAgent`, optional): Агент волны.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    header: Optional[str] = None
    animation_url: Optional[str] = None
    background_image_url: Optional[str] = None
    station_id: Optional[str] = None
    seeds: Optional[List[str]] = None
    colors: Optional['WaveColors'] = None
    agent: Optional['WaveAgent'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.station_id, self.seeds)
