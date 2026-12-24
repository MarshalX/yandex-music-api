from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class Q2vSuggestionFeedback(YandexMusicModel):
    """Класс, представляющий действие пользователя с подсказкой запроса для волны.

    Note:
        Объект отправляется в :meth:`yandex_music.Client.search_q2v_suggestions_feedback`.

        Известные значения поля `type`: `VIEW`, `CLICK`.

    Attributes:
        type (:obj:`str`): Тип действия.
        query (:obj:`str`): Текст подсказки.
        suggestions_request_id (:obj:`str`): Уникальный идентификатор запроса подсказок.
        position (:obj:`int`): Позиция подсказки, начиная с нуля.
        timestamp (:obj:`str`, optional): Дата и время действия в формате ISO 8601. По умолчанию время отправки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: str
    query: str
    suggestions_request_id: str
    position: int
    timestamp: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.type,
            self.query,
            self.suggestions_request_id,
            self.position,
            self.timestamp,
        )
