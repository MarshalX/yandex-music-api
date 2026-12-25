from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SkeletonPlaylistSummary(YandexMusicModel):
    """Класс, представляющий сводку по плейлисту в блоке скелетона.

    Attributes:
        count (:obj:`int`, optional): Количество треков.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    count: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.count,)
