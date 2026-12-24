from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SearchFilter, SearchMixedItem


@model
class SearchMixed(YandexMusicModel):
    """Класс, представляющий смешанные результаты поиска.

    Attributes:
        search_request_id (:obj:`str`, optional): Уникальный идентификатор запроса.
        text (:obj:`str`, optional): Текст запроса.
        results (:obj:`list` из :obj:`yandex_music.SearchMixedItem`, optional): Результаты.
        best_results (:obj:`list` из :obj:`yandex_music.SearchMixedItem`, optional): Лучшие результаты.
        q2v_results (:obj:`list` из :obj:`yandex_music.SearchMixedItem`, optional): Волны, подобранные по тексту
            запроса.
        filters (:obj:`list` из :obj:`yandex_music.SearchFilter`, optional): Доступные фильтры.
        last_page (:obj:`bool`, optional): Последняя ли страница.
        per_page (:obj:`int`, optional): Количество результатов на странице.
        misspell_corrected (:obj:`bool`, optional): Исправлен ли запрос.
        misspell_result (:obj:`str`, optional): Исправленный текст запроса.
        misspell_original (:obj:`str`, optional): Исходный текст запроса.
        response_type (:obj:`str`, optional): Тип ответа.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    search_request_id: Optional[str] = None
    text: Optional[str] = None
    results: Optional[List['SearchMixedItem']] = None
    best_results: Optional[List['SearchMixedItem']] = None
    q2v_results: Optional[List['SearchMixedItem']] = None
    filters: Optional[List['SearchFilter']] = None
    last_page: Optional[bool] = None
    per_page: Optional[int] = None
    misspell_corrected: Optional[bool] = None
    misspell_result: Optional[str] = None
    misspell_original: Optional[str] = None
    response_type: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.search_request_id,
            self.text,
            self.results,
            self.best_results,
            self.q2v_results,
            self.filters,
            self.last_page,
            self.per_page,
            self.misspell_corrected,
            self.misspell_result,
            self.misspell_original,
            self.response_type,
        )
