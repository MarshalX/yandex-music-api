from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RadioRegion(YandexMusicModel):
    """Класс, представляющий регион эфирного радио.

    Attributes:
        slug (:obj:`str`, optional): Уникальный идентификатор региона (например, `moscow`).
        name (:obj:`str`, optional): Название.
        comment (:obj:`str`, optional): Пояснение.
        is_pinned (:obj:`bool`, optional): Закреплён ли регион в начале списка. Возвращается только в списке регионов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    slug: Optional[str] = None
    name: Optional[str] = None
    comment: Optional[str] = None
    is_pinned: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.slug,)
