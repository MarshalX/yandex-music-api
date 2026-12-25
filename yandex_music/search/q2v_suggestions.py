from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Q2vSuggestion


@model
class Q2vSuggestions(YandexMusicModel):
    """Класс, представляющий подсказки для создания волны по запросу.

    Attributes:
        suggestions_request_id (:obj:`str`, optional): Уникальный идентификатор запроса подсказок.
        items (:obj:`list` из :obj:`yandex_music.Q2vSuggestion`, optional): Подсказки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    suggestions_request_id: Optional[str] = None
    items: Optional[List['Q2vSuggestion']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.suggestions_request_id, self.items)
