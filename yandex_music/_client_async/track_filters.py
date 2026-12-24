from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import TrackFilter, TrackFilters
from yandex_music._client_async import log
from yandex_music._client_base import ClientBase

if TYPE_CHECKING:
    from yandex_music.utils.request_async import Request


class TrackFiltersMixin(ClientBase):
    """Фильтры треков.

    Миксин для методов, связанных с фильтрами треков.
    """

    _request: 'Request'

    @log
    async def track_filter(
        self,
        filter_id: str,
        *args: Any,
        **kwargs: Any,
    ) -> Optional[TrackFilter]:
        """Получение названия фильтра треков.

        Note:
            Поле `tracks` в ответе не заполняется.

        Args:
            filter_id (:obj:`str`): Уникальный идентификатор фильтра.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackFilter` | :obj:`None`: Фильтр или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/filters/{filter_id}'

        result = await self._request.get(url, *args, **kwargs)

        return TrackFilter.de_json(result, self)

    @log
    async def track_filters(
        self,
        track_ids: List[Union[str, int]],
        **kwargs: Any,
    ) -> Optional[TrackFilters]:
        """Получение фильтров, подходящих к набору треков.

        Note:
            Для короткого списка треков API возвращает пустой список фильтров.

        Args:
            track_ids (:obj:`list` из :obj:`str` | :obj:`int`): Уникальные идентификаторы треков.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackFilters` | :obj:`None`: Фильтры или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/filters/tracks'

        body: Dict[str, Any] = {'trackIds': track_ids}

        result = await self._request.post(url, json=body, **kwargs)

        return TrackFilters.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`track_filter`
    trackFilter = track_filter
    #: Псевдоним для :attr:`track_filters`
    trackFilters = track_filters
