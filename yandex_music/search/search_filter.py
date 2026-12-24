from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SearchFilter(YandexMusicModel):
    """Класс, представляющий фильтр результатов поиска.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор фильтра.
        display_name (:obj:`str`, optional): Отображаемое название.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    display_name: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.display_name)
