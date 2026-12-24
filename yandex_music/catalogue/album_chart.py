from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import AlbumChartItem, ClientType


@model
class AlbumChart(YandexMusicModel):
    """Класс, представляющий чарт альбомов.

    Note:
        Используется для чарта подкастов.

    Attributes:
        chart_type (:obj:`str`, optional): Тип чарта.
        type_for_from (:obj:`str`, optional): Откуда начато воспроизведение.
        title (:obj:`str`, optional): Заголовок.
        description (:obj:`str`, optional): Описание.
        chart_positions (:obj:`list` из :obj:`yandex_music.AlbumChartItem`, optional): Альбомы с позициями.
        background_image_url (:obj:`str`, optional): Ссылка на фоновое изображение.
        background_video_url (:obj:`str`, optional): Ссылка на фоновое видео.
        background_video_id (:obj:`str`, optional): Уникальный идентификатор фонового видео.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    chart_type: Optional[str] = None
    type_for_from: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    chart_positions: Optional[List['AlbumChartItem']] = None
    background_image_url: Optional[str] = None
    background_video_url: Optional[str] = None
    background_video_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.chart_type, self.title, self.chart_positions)
