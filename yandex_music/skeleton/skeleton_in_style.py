from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonInStyleTab


@model
class SkeletonInStyle(YandexMusicModel):
    """Класс, представляющий блок скелетона с альбомами в стиле исполнителей.

    Attributes:
        in_style_tabs (:obj:`list` из :obj:`yandex_music.SkeletonInStyleTab`, optional): Вкладки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    in_style_tabs: Optional[List['SkeletonInStyleTab']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.in_style_tabs,)
