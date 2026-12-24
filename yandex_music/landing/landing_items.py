from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, LandingItem, LandingItemsWeb, Pager


@model
class LandingItems(YandexMusicModel):
    """Класс, представляющий содержимое блока лендинга.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        items (:obj:`list` из :obj:`yandex_music.LandingItem`, optional): Элементы.
        pager (:obj:`yandex_music.Pager`, optional): Пагинатор.
        web (:obj:`yandex_music.LandingItemsWeb`, optional): Данные для веб-версии.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    items: Optional[List['LandingItem']] = None
    pager: Optional['Pager'] = None
    web: Optional['LandingItemsWeb'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.items)
