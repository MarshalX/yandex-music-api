###############################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/search.py. DON'T EDIT IT BY HANDS #
###############################################################################################

from typing import TYPE_CHECKING, Any, List, Optional, Sequence, Union

from yandex_music import Q2vSuggestionFeedback, Search, SearchFeedback, SearchMixed, SearchMixedItem, Suggestions
from yandex_music._client import log
from yandex_music._client_base import ClientBase, UserIdType, to_str_list, utc_now_iso
from yandex_music.exceptions import BadRequestError
from yandex_music.utils.request_body import to_request_body

SEARCH_MIXED_TYPES = (
    'album',
    'artist',
    'playlist',
    'track',
    'ugc_track',
    'wave',
    'podcast',
    'podcast_episode',
    'clip',
    'concert',
)
SEARCH_HISTORY_TYPES = ('artist', 'album', 'track', 'playlist', 'wave', 'podcast', 'podcast_episode')

if TYPE_CHECKING:
    from yandex_music.utils.request import Request


class SearchMixin(ClientBase):
    """Поиск.

    Миксин для методов поиска.
    """

    _request: 'Request'

    @log
    def search(
        self,
        text: str,
        nocorrect: bool = False,
        type_: str = 'all',
        page: int = 0,
        playlist_in_best: bool = True,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[Search]:
        """Осуществление поиска по запросу и типу, получение результатов.

        Note:
            Известные значения для поля `type_`: `all`, `artist`, `user`, `album`, `playlist`, `track`, `podcast`,
            `podcast_episode`.

            При поиске `type=all` не возвращаются подкасты и эпизоды. Указывайте конкретный тип для поиска.

        Args:
            text (:obj:`str`): Текст запроса.
            nocorrect (:obj:`bool`): Если :obj:`False`, то ошибочный запрос будет исправлен. Например, запрос
                "Гражданская абарона" будет исправлен на "Гражданская оборона".
            type_ (:obj:`str`): Среди какого типа искать (трек, плейлист, альбом, исполнитель, пользователь, подкаст).
            page (:obj:`int`): Номер страницы.
            playlist_in_best (:obj:`bool`): Выдавать ли плейлисты лучшим вариантом поиска.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Search` | :obj:`None`: Результаты поиска или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/search'

        params = {
            'text': text,
            'nocorrect': str(nocorrect),
            'type': type_,
            'page': page,
            'playlist-in-best': str(playlist_in_best),
        }

        result = self._request.get(url, params, *args, **kwargs)

        if isinstance(result, str):
            raise BadRequestError(result)

        return Search.de_json(result, self)

    @log
    def search_suggest(self, part: str, *args: Any, **kwargs: Any) -> Optional[Suggestions]:
        """Получение подсказок по введенной части поискового запроса.

        Args:
            part (:obj:`str`): Часть поискового запроса.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Suggestions` | :obj:`None`: Подсказки для запроса или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/search/suggest'

        result = self._request.get(url, {'part': part}, *args, **kwargs)

        return Suggestions.de_json(result, self)

    @log
    def search_instant_mixed(
        self,
        text: str,
        types: Union[str, Sequence[str]] = SEARCH_MIXED_TYPES,
        filter_: Optional[str] = None,
        page: int = 0,
        page_size: int = 36,
        nocorrect: bool = False,
        with_best_results: bool = True,
        with_likes_count: bool = True,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[SearchMixed]:
        """Поиск со смешанными результатами.

        Note:
            Известные значения для аргумента `types`: `album`, `artist`, `playlist`, `track`, `ugc_track`, `wave`,
            `podcast`, `podcast_episode`, `clip`, `concert`.

            Известные значения для аргумента `filter_`: `top`, `track`, `clip`, `album`, `artist`, `playlist`,
            `kids-music`, `kids-playlist`, `spoken-playlist`, `podcast`, `book`, `kids-podcast`, `kids-book`, `waves`,
            `concert`. Подходящие запросу фильтры есть в поле `filters` ответа.

        Args:
            text (:obj:`str`): Текст запроса.
            types (:obj:`str` | :obj:`list` из :obj:`str`, optional): Типы искомых объектов.
            filter_ (:obj:`str`, optional): Фильтр результатов.
            page (:obj:`int`, optional): Номер страницы.
            page_size (:obj:`int`, optional): Количество результатов на странице.
            nocorrect (:obj:`bool`, optional): Отключить ли исправление ошибок в запросе.
            with_best_results (:obj:`bool`, optional): Вернуть ли лучшие результаты.
            with_likes_count (:obj:`bool`, optional): Вернуть ли количество отметок "Мне нравится".
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.SearchMixed` | :obj:`None`: Результаты поиска или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/search/instant/mixed'

        params = {
            'text': text,
            'type': ','.join(to_str_list(types)),
            'page': page,
            'pageSize': page_size,
            'nocorrect': str(nocorrect).lower(),
            'withBestResults': str(with_best_results).lower(),
            'withLikesCount': str(with_likes_count).lower(),
        }
        if filter_ is not None:
            params['filter'] = filter_

        result = self._request.get(url, params, *args, **kwargs)

        return SearchMixed.de_json(result, self)

    @log
    def search_feedback(self, feedback: SearchFeedback, **kwargs: Any) -> bool:
        """Отправка действия пользователя с результатом поиска.

        Note:
            Незаполненные поля `timestamp` и `client_now` заменяются текущим временем.

        Args:
            feedback (:obj:`yandex_music.SearchFeedback`): Действие с результатом.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/search/feedback'

        now = utc_now_iso()
        body = {'timestamp': now, 'clientNow': now, **to_request_body(feedback)}

        _ = self._request.post(url, json=body, **kwargs)

        return True

    @log
    def users_search_history(
        self,
        types: Union[str, Sequence[str]] = SEARCH_HISTORY_TYPES,
        user_id: UserIdType = None,
        *args: Any,
        **kwargs: Any,
    ) -> List[SearchMixedItem]:
        """Получение истории поиска.

        Args:
            types (:obj:`str` | :obj:`list` из :obj:`str`, optional): Типы объектов, которые нужно вернуть.
            user_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор пользователя. Если не указан
                используется ID текущего пользователя.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.SearchMixedItem`: Объекты, открытые из поиска.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if user_id is None and self.account_uid is not None:
            user_id = self.account_uid

        url = f'{self.base_url}/users/{user_id}/search-history'

        result = self._request.get(url, {'supportedTypes': ','.join(to_str_list(types))}, *args, **kwargs)

        return list(SearchMixedItem.de_list(result, self))

    @log
    def users_search_history_clear(self, user_id: UserIdType = None, *args: Any, **kwargs: Any) -> bool:
        """Очистка истории поиска.

        Note:
            Удаляет всю историю без возможности восстановления.

        Args:
            user_id (:obj:`str` | :obj:`int`, optional): Уникальный идентификатор пользователя. Если не указан
                используется ID текущего пользователя.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if user_id is None and self.account_uid is not None:
            user_id = self.account_uid

        url = f'{self.base_url}/users/{user_id}/search-history/clear'

        _ = self._request.get(url, *args, **kwargs)

        return True

    @log
    def search_q2v_suggestions_feedback(
        self, events: Union[Q2vSuggestionFeedback, Sequence[Q2vSuggestionFeedback]], **kwargs: Any
    ) -> bool:
        """Отправка показов и нажатий подсказок запроса для волны.

        Note:
            Незаполненное поле `timestamp` заменяется текущим временем.

        Args:
            events (:obj:`list` из :obj:`yandex_music.Q2vSuggestionFeedback`): Действия. Можно передать и одно.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/search/suggestions/q2v/feedback'

        now = utc_now_iso()
        items = [events] if isinstance(events, Q2vSuggestionFeedback) else events
        body = {'events': [{'timestamp': now, **to_request_body(event)} for event in items]}

        _ = self._request.post(url, json=body, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`search_suggest`
    searchSuggest = search_suggest
    #: Псевдоним для :attr:`search_instant_mixed`
    searchInstantMixed = search_instant_mixed
    #: Псевдоним для :attr:`search_feedback`
    searchFeedback = search_feedback
    #: Псевдоним для :attr:`users_search_history`
    usersSearchHistory = users_search_history
    #: Псевдоним для :attr:`users_search_history_clear`
    usersSearchHistoryClear = users_search_history_clear
    #: Псевдоним для :attr:`search_q2v_suggestions_feedback`
    searchQ2VSuggestionsFeedback = search_q2v_suggestions_feedback
