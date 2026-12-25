from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonContentTab


@model
class SkeletonContentTabs(YandexMusicModel):
    """Класс, представляющий блок скелетона с вкладками.

    Attributes:
        tabs (:obj:`list` из :obj:`yandex_music.SkeletonContentTab`, optional): Вкладки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    tabs: Optional[List['SkeletonContentTab']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.tabs,)
