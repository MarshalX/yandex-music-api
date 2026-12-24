from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DynamicPageAnchor


@model
class DynamicPageTriggers(YandexMusicModel):
    """Класс, представляющий триггеры динамических страниц.

    Attributes:
        triggers (:obj:`list` из :obj:`yandex_music.DynamicPageAnchor`, optional): Якоря с триггерами.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    triggers: Optional[List['DynamicPageAnchor']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.triggers,)
