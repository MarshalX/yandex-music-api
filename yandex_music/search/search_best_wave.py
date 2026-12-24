from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WaveAgent, WaveColors


@model
class SearchBestWave(YandexMusicModel):
    """Класс, представляющий волну среди лучших результатов поиска.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        header (:obj:`str`, optional): Надзаголовок.
        station_id (:obj:`str`, optional): Уникальный идентификатор станции.
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
        animation_url (:obj:`str`, optional): Ссылка на анимацию.
        background_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        image_url (:obj:`str`, optional): Ссылка на изображение.
        compact_image_url (:obj:`str`, optional): Ссылка на уменьшенное изображение.
        colors (:obj:`yandex_music.WaveColors`, optional): Цвета.
        agent (:obj:`yandex_music.WaveAgent`, optional): Оформление волны.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    header: Optional[str] = None
    station_id: Optional[str] = None
    seeds: Optional[List[str]] = None
    animation_url: Optional[str] = None
    background_image_url: Optional[str] = None
    image_url: Optional[str] = None
    compact_image_url: Optional[str] = None
    colors: Optional['WaveColors'] = None
    agent: Optional['WaveAgent'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.title,
            self.header,
            self.station_id,
            self.seeds,
            self.animation_url,
            self.background_image_url,
            self.image_url,
            self.compact_image_url,
            self.colors,
            self.agent,
        )
