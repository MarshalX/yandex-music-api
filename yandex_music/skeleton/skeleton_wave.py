from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Wave, WaveAgent, WaveColors


@model
class SkeletonWave(YandexMusicModel):
    """Класс, представляющий волну в блоке скелетона.

    Note:
        Поле `wave` приходит в блоках, где волна описана отдельным объектом.

    Attributes:
        title (:obj:`str`, optional): Название.
        header (:obj:`str`, optional): Заголовок.
        station_id (:obj:`str`, optional): Идентификатор станции (например, `genre:rock`).
        seeds (:obj:`list` из :obj:`str`, optional): Сиды волны.
        animation_url (:obj:`str`, optional): Ссылка на анимацию.
        background_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        compact_image_url (:obj:`str`, optional): Ссылка на компактное изображение.
        colors (:obj:`yandex_music.WaveColors`, optional): Цвета.
        agent (:obj:`yandex_music.WaveAgent`, optional): Агент волны.
        wave (:obj:`yandex_music.Wave`, optional): Волна.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    header: Optional[str] = None
    station_id: Optional[str] = None
    seeds: Optional[List[str]] = None
    animation_url: Optional[str] = None
    background_image_url: Optional[str] = None
    compact_image_url: Optional[str] = None
    colors: Optional['WaveColors'] = None
    agent: Optional['WaveAgent'] = None
    wave: Optional['Wave'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.station_id, self.seeds, self.wave)
