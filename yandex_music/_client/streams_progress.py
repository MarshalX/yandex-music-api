#########################################################################################################
# THIS IS AUTO GENERATED COPY OF yandex_music/_client_async/streams_progress.py. DON'T EDIT IT BY HANDS #
#########################################################################################################

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Union

from yandex_music import JSONType, StreamsProgress, TrackStream
from yandex_music._client import log
from yandex_music._client_base import ClientBase, utc_now_iso
from yandex_music.utils.request_body import to_request_body

if TYPE_CHECKING:
    from yandex_music.utils.request import Request

_FIRST_SYNC_TIMESTAMP = '1970-01-01T00:00:00.000Z'


class StreamsProgressMixin(ClientBase):
    """Позиции прослушивания.

    Миксин для методов, связанных с позициями прослушивания подкастов и книг.
    """

    _request: 'Request'

    @log
    def streams_progress_sync(
        self,
        last_sync_timestamp: Optional[str] = None,
        track_streams: Optional[List[TrackStream]] = None,
        **kwargs: Any,
    ) -> Optional[StreamsProgress]:
        """Синхронизация позиций прослушивания подкастов и книг.

        Note:
            Отправляет локальные изменения и возвращает изменения с других устройств. Для следующего запроса используйте
            `last_sync_timestamp` из ответа.

        Args:
            last_sync_timestamp (:obj:`str`, optional): Дата и время прошлой синхронизации в формате ISO 8601.
                Если не указаны, возвращаются все позиции.
            track_streams (:obj:`list` из :obj:`yandex_music.TrackStream`, optional): Изменённые позиции.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.StreamsProgress` | :obj:`None`: Изменённые позиции или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/streams/progress/sync'

        body: Dict[str, JSONType] = {
            'lastSyncTimestamp': last_sync_timestamp if last_sync_timestamp is not None else _FIRST_SYNC_TIMESTAMP,
            'trackStreams': [to_request_body(stream) for stream in track_streams] if track_streams is not None else [],
        }

        result = self._request.post(url, json=body, **kwargs)

        return StreamsProgress.de_json(result, self)

    @log
    def streams_progress_save_current(
        self,
        track_id: Union[str, int],
        position_sec: float,
        track_length_sec: float,
        finished: bool = False,
        timestamp: Optional[str] = None,
        **kwargs: Any,
    ) -> bool:
        """Сохранение текущей позиции прослушивания выпуска подкаста или главы книги.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            position_sec (:obj:`float`): Позиция прослушивания в секундах.
            track_length_sec (:obj:`float`): Длительность в секундах.
            finished (:obj:`bool`, optional): Дослушан ли трек.
            timestamp (:obj:`str`, optional): Дата и время в формате ISO 8601. По умолчанию текущие.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/streams/progress/save-current'

        params = {
            'trackId': track_id,
            'positionSec': position_sec,
            'trackLengthSec': track_length_sec,
            'finished': str(finished).lower(),
            'timestamp': timestamp if timestamp is not None and timestamp != '' else utc_now_iso(),
        }

        _ = self._request.post(url, params=params, **kwargs)

        return True

    @log
    def streams_progress_mark_finished(self, track_id: Union[str, int], **kwargs: Any) -> bool:
        """Отметка выпуска подкаста или главы книги дослушанными.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/streams/progress/mark-finished'

        _ = self._request.post(url, params={'trackId': track_id}, **kwargs)

        return True

    @log
    def streams_progress_mark_unfinished(self, track_id: Union[str, int], **kwargs: Any) -> bool:
        """Снятие отметки о прослушивании с выпуска подкаста или главы книги.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/streams/progress/mark-unfinished'

        _ = self._request.post(url, params={'trackId': track_id}, **kwargs)

        return True

    @log
    def streams_progress_mark_album_finished(self, album_id: Union[str, int], **kwargs: Any) -> bool:
        """Отметка подкаста или книги дослушанными целиком.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/streams/progress/mark-album-finished'

        _ = self._request.post(url, params={'albumId': album_id}, **kwargs)

        return True

    @log
    def streams_progress_mark_album_unfinished(self, album_id: Union[str, int], **kwargs: Any) -> bool:
        """Снятие отметки о прослушивании с подкаста или книги целиком.

        Args:
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/streams/progress/mark-album-unfinished'

        _ = self._request.post(url, params={'albumId': album_id}, **kwargs)

        return True

    # camelCase псевдонимы

    #: Псевдоним для :attr:`streams_progress_sync`
    streamsProgressSync = streams_progress_sync
    #: Псевдоним для :attr:`streams_progress_save_current`
    streamsProgressSaveCurrent = streams_progress_save_current
    #: Псевдоним для :attr:`streams_progress_mark_finished`
    streamsProgressMarkFinished = streams_progress_mark_finished
    #: Псевдоним для :attr:`streams_progress_mark_unfinished`
    streamsProgressMarkUnfinished = streams_progress_mark_unfinished
    #: Псевдоним для :attr:`streams_progress_mark_album_finished`
    streamsProgressMarkAlbumFinished = streams_progress_mark_album_finished
    #: Псевдоним для :attr:`streams_progress_mark_album_unfinished`
    streamsProgressMarkAlbumUnfinished = streams_progress_mark_album_unfinished
