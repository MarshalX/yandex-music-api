from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RotorCacheInterval


@model
class RotorCacheRecommendation(YandexMusicModel):
    """Класс, представляющий рекомендации для умного кеша.

    Attributes:
        tracks_to_add (:obj:`list` из :obj:`str`, optional): Идентификаторы треков, которые нужно сохранить.
        tracks_to_delete (:obj:`list` из :obj:`str`, optional): Идентификаторы треков, которые нужно удалить.
        download_intervals (:obj:`list` из :obj:`yandex_music.RotorCacheInterval`, optional): Интервалы времени для
            загрузки.
        next_request_time (:obj:`int`, optional): Время следующего запроса (Unix-время в секундах).
        program_data (:obj:`list` из :obj:`int`, optional): Данные для офлайн-рекомендаций.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    tracks_to_add: Optional[List[str]] = None
    tracks_to_delete: Optional[List[str]] = None
    download_intervals: Optional[List['RotorCacheInterval']] = None
    next_request_time: Optional[int] = None
    program_data: Optional[List[int]] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.tracks_to_add, self.tracks_to_delete, self.next_request_time)
