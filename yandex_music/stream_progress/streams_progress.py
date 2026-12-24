from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, TrackStream


@model
class StreamsProgress(YandexMusicModel):
    """Класс, представляющий позиции прослушивания, изменённые после последней синхронизации.

    Attributes:
        last_sync_timestamp (:obj:`str`, optional): Дата и время синхронизации для следующего запроса.
        track_streams (:obj:`list` из :obj:`yandex_music.TrackStream`, optional): Позиции прослушивания.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    last_sync_timestamp: Optional[str] = None
    track_streams: Optional[List['TrackStream']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.last_sync_timestamp, self.track_streams)
