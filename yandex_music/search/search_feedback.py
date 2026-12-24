from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SearchFeedback(YandexMusicModel):
    """Класс, представляющий действие пользователя с результатом поиска.

    Note:
        Объект отправляется в :meth:`yandex_music.Client.search_feedback`. Незаполненные поля в запрос не попадают.

        Для действия с результатом заполните `entity_id`, `position`, `absolute_position`, `block_position` и
        `absolute_block_position`, иначе сервер может ответить ошибкой.

        Известные значения поля `click_type`: `play`, `fridge`, `navigate`, `like`.

    Attributes:
        search_request_id (:obj:`str`): Уникальный идентификатор запроса из :class:`yandex_music.SearchMixed`.
        query (:obj:`str`, optional): Текст запроса.
        entity_id (:obj:`str`, optional): Уникальный идентификатор результата вида `type:id`.
        click_type (:obj:`str`, optional): Тип действия.
        timestamp (:obj:`str`, optional): Дата и время действия в формате ISO 8601.
        client_now (:obj:`str`, optional): Дата и время отправки в формате ISO 8601.
        page (:obj:`int`, optional): Номер страницы.
        position (:obj:`int`, optional): Позиция результата в блоке.
        absolute_position (:obj:`int`, optional): Позиция результата среди всех блоков.
        block_type (:obj:`str`, optional): Тип блока.
        block_position (:obj:`int`, optional): Позиция блока.
        absolute_block_position (:obj:`int`, optional): Позиция блока среди всех страниц.
        client_search_context (:obj:`str`, optional): Раздел, из которого выполнен поиск.
        search_type (:obj:`str`, optional): Тип поиска.
        corrected_query (:obj:`str`, optional): Исправленный текст запроса.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    search_request_id: str
    query: Optional[str] = None
    entity_id: Optional[str] = None
    click_type: Optional[str] = None
    timestamp: Optional[str] = None
    client_now: Optional[str] = None
    page: Optional[int] = None
    position: Optional[int] = None
    absolute_position: Optional[int] = None
    block_type: Optional[str] = None
    block_position: Optional[int] = None
    absolute_block_position: Optional[int] = None
    client_search_context: Optional[str] = None
    search_type: Optional[str] = None
    corrected_query: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.search_request_id, self.entity_id, self.click_type, self.timestamp)
