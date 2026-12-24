from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Album, ChartPosition, ClientType


@model
class AlbumChartItem(YandexMusicModel):
    """Класс, представляющий альбом в чарте.

    Attributes:
        album (:obj:`yandex_music.Album`, optional): Альбом.
        chart_position (:obj:`yandex_music.ChartPosition`, optional): Позиция в чарте.
        block_entity_data_id (:obj:`str`, optional): Уникальный идентификатор данных сущности в блоке.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album: Optional['Album'] = None
    chart_position: Optional['ChartPosition'] = None
    block_entity_data_id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.album, self.chart_position)
