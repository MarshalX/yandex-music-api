from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, TrackAvailability


@model
class TracksAvailability(YandexMusicModel):
    """Класс, представляющий доступность треков.

    Attributes:
        availabilities (:obj:`list` из :obj:`yandex_music.TrackAvailability`, optional): Доступность каждого трека.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    availabilities: Optional[List['TrackAvailability']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.availabilities,)
