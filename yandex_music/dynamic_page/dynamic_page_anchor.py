from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DynamicPageTrigger


@model
class DynamicPageAnchor(YandexMusicModel):
    """Класс, представляющий якорь динамической страницы и его триггеры.

    Attributes:
        anchor_id (:obj:`str`, optional): Уникальный идентификатор якоря.
        triggers (:obj:`list` из :obj:`yandex_music.DynamicPageTrigger`, optional): Триггеры якоря.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    anchor_id: Optional[str] = None
    triggers: Optional[List['DynamicPageTrigger']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.anchor_id, self.triggers)
