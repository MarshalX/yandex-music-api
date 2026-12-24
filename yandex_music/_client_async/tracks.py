from typing import TYPE_CHECKING, Any, List, Optional, Sequence, Union

from yandex_music import (
    DownloadInfo,
    FileDownloadInfo,
    FileInfo,
    FileInfoBatch,
    LyricView,
    LyricViewsStatus,
    Play,
    ShotEvent,
    SimilarTracks,
    Supplement,
    Track,
    TrackAvailability,
    TrackFullInfo,
    TrackLyrics,
    TracksAvailability,
    TrackSimilarEntities,
    TracksV2,
    TrackTrailer,
    TrackV2,
)
from yandex_music._client_async import log
from yandex_music._client_async._batch import _BatchMixin
from yandex_music._client_base import is_dict, to_str_list, utc_now_iso
from yandex_music.utils.request_body import to_request_body
from yandex_music.utils.sign_request import DESKTOP_CLIENT, get_file_info_sign, get_sign_request

FILE_INFO_CODECS = ['flac', 'flac-mp4', 'aac-mp4', 'he-aac-mp4', 'aac', 'he-aac', 'mp3']

if TYPE_CHECKING:
    from yandex_music.utils.request_async import Request


class TracksMixin(_BatchMixin):
    """Треки.

    Миксин для методов, связанных с треками.
    """

    _request: 'Request'

    @log
    async def tracks(
        self,
        track_ids: Union[Sequence[Union[str, int]], int, str],
        with_positions: bool = True,
        *args: Any,
        **kwargs: Any,
    ) -> List[Track]:
        """Получение трека/треков.

        Args:
            track_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор трека или треков.
            with_positions (:obj:`bool`, optional): С позициями TODO.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.Track`: Трек или Треки.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return await self._get_list('track', track_ids, {'with-positions': str(with_positions)}, *args, **kwargs)

    @log
    async def tracks_download_info(
        self,
        track_id: Union[str, int],
        get_direct_links: bool = False,
        *args: Any,
        **kwargs: Any,
    ) -> List[DownloadInfo]:
        """Получение информации о доступных вариантах загрузки трека.

        Args:
            track_id (:obj:`str` | :obj:`list` из :obj:`str`): Уникальный идентификатор трека или треков.
            get_direct_links (:obj:`bool`, optional): Получить ли при вызове метода прямую ссылку на загрузку.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`list` из :obj:`yandex_music.DownloadInfo` | :obj:`None`: Варианты загрузки трека или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/download-info'

        result = await self._request.get(url, *args, **kwargs)

        return await DownloadInfo.de_list_async(result, self, get_direct_links)

    @log
    async def tracks_file_info(
        self,
        track_id: Union[str, int],
        quality: str = 'lossless',
        codecs: Optional[List[str]] = None,
        transport: str = 'raw',
        **kwargs: Any,
    ) -> Optional[FileInfo]:
        """Получение информации о файле трека, в том числе в lossless качестве.

        Note:
            Для работы с методом необходима авторизация. Для `lossless` нужна подписка.

            Известные значения для аргумента `quality`: `lossless`, `hq`, `nq`.

            Известные значения для аргумента `transport`: `raw`, `encraw`. Файл в `encraw` расшифровывается при
            загрузке через :class:`yandex_music.FileDownloadInfo`, для этого нужен пакет `cryptography`.

            Сервер сам выбирает кодек из переданных, отдавая предпочтение `quality`. Если трек недоступен в
            запрошенном качестве, вернётся лучший доступный вариант.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            quality (:obj:`str`, optional): Качество.
            codecs (:obj:`list` из :obj:`str`, optional): Допустимые кодеки. По умолчанию все известные.
            transport (:obj:`str`, optional): Способ доставки файла.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FileInfo` | :obj:`None`: Информация о файле трека.

        Raises:
            :class:`yandex_music.exceptions.UnauthorizedError`: Метод вызван без авторизации или подпись неверна.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/get-file-info'

        if codecs is None:
            codecs = FILE_INFO_CODECS

        sign = get_file_info_sign(track_id, quality, codecs, transport)
        params = {
            'ts': sign.timestamp,
            'trackId': track_id,
            'quality': quality,
            'codecs': ','.join(codecs),
            'transports': transport,
            'sign': sign.value,
        }

        result = await self._request.get(
            url, params=params, headers={'X-Yandex-Music-Client': DESKTOP_CLIENT}, **kwargs
        )

        return FileInfo.de_json(result, self)

    @log
    async def track_supplement(self, track_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[Supplement]:
        """Получение дополнительной информации о треке.

        Warning:
            Получение текста из дополнительной информации устарело. Используйте
            :func:`yandex_music.ClientAsync.tracks_lyrics`.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.Supplement`: Дополнительная информация о треке.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/supplement'

        result = await self._request.get(url, *args, **kwargs)

        return Supplement.de_json(result, self)

    @log
    async def tracks_lyrics(
        self,
        track_id: Union[str, int],
        format_: str = 'TEXT',
        **kwargs: Any,
    ) -> Optional[TrackLyrics]:
        """Получение текста трека.

        Note:
            Для работы с методом необходима авторизация.

            Известные значения для аргумента format:
                - `LRC` - формат с временными метками.
                - `TEXT` - простой текст.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            format_ (:obj:`str`): Формат текста.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackLyrics` | :obj:`None`: Информация о тексте трека.

        Raises:
            :class:`yandex_music.exceptions.UnauthorizedError`: Метод вызван без авторизации.
            :class:`yandex_music.exceptions.NotFoundError`: Текст у трека отсутствует.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/lyrics'

        sign = get_sign_request(track_id)
        params = {
            'format': format_,
            'timeStamp': sign.timestamp,
            'sign': sign.value,
        }

        result = await self._request.get(url, params=params, **kwargs)

        return TrackLyrics.de_json(result, self)

    @log
    async def tracks_similar(self, track_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[SimilarTracks]:
        """Получение похожих треков.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.SimilarTracks`: Похожие треки на другой трек.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/similar'

        result = await self._request.get(url, *args, **kwargs)

        return SimilarTracks.de_json(result, self)

    @log
    async def play_audio(
        self,
        track_id: Union[str, int],
        from_: str,
        album_id: Union[str, int],
        playlist_id: Optional[str] = None,
        from_cache: bool = False,
        play_id: Optional[str] = None,
        uid: Optional[int] = None,
        timestamp: Optional[str] = None,
        track_length_seconds: int = 0,
        total_played_seconds: float = 0,
        end_position_seconds: float = 0,
        client_now: Optional[str] = None,
        *args: Any,
        **kwargs: Any,
    ) -> bool:
        """Метод для отправки текущего состояния прослушиваемого трека.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            from_ (:obj:`str`): Наименования клиента с которого происходит прослушивание.
            album_id (:obj:`str` | :obj:`int`): Уникальный идентификатор альбома.
            playlist_id (:obj:`str`, optional): Уникальный идентификатор плейлиста, если таковой прослушивается.
            from_cache (:obj:`bool`, optional): Проигрывается ли трек с кеша.
            play_id (:obj:`str`, optional): Уникальный идентификатор проигрывания.
            uid (:obj:`int`, optional): Уникальный идентификатор пользователя.
            timestamp (:obj:`str`, optional): Текущая дата и время в ISO.
            track_length_seconds (:obj:`int`, optional): Продолжительность трека в секундах.
            total_played_seconds (:obj:`float`, optional): Сколько было всего воспроизведено трека в секундах.
            end_position_seconds (:obj:`float`, optional): Окончательное значение воспроизведенных секунд.
            client_now (:obj:`str`, optional): Текущая дата и время клиента в ISO.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True` при успешном выполнении запроса, иначе :obj:`False`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        if uid is None and self.account_uid is not None:
            uid = self.account_uid

        url = f'{self.base_url}/play-audio'

        if timestamp is None or timestamp == '':
            timestamp = utc_now_iso()

        if client_now is None or client_now == '':
            client_now = utc_now_iso()

        data = {
            'track-id': track_id,
            'from-cache': str(from_cache),
            'from': from_,
            'play-id': play_id if play_id is not None else '',
            'uid': uid,
            'timestamp': timestamp,
            'track-length-seconds': track_length_seconds,
            'total-played-seconds': total_played_seconds,
            'end-position-seconds': end_position_seconds,
            'album-id': album_id,
            'playlist-id': playlist_id,
            'client-now': client_now,
        }

        result = await self._request.post(url, data, *args, **kwargs)

        return result == 'ok'

    @log
    async def after_track(
        self,
        next_track_id: Union[str, int],
        context_item: str,
        prev_track_id: Optional[Union[str, int]] = None,
        context: str = 'playlist',
        types: str = 'shot',
        from_: str = 'mobile-landing-origin-default',
        *args: Any,
        **kwargs: Any,
    ) -> Optional[ShotEvent]:
        """Получение рекламы или шота от Алисы после трека.

        Note:
            При получения шота от Алисы `prev_track_id` можно не указывать.

            Если `context = 'playlist'`, то в `context_item` необходимо передать `{OWNER_PLAYLIST}:{ID_PLAYLIST}`.
            Плейлист с Алисой имеет владельца с `id = 940441070`.

            ID плейлиста можно получить из блоков landing'a. Получить шот чужого плейлиста нельзя.

            Известные значения `context`: `playlist`.

            Известные значения `types`: `shot`, `ad`.

        Args:
            prev_track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор предыдущего трека.
            next_track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор следующего трека.
            context_item (:obj:`str`): Уникальный идентификатор контекста.
            context (:obj:`str`, optional): Место, откуда было вызвано получение.
            types (:obj:`str`, optional): Тип того, что вернуть после трека.
            from_ (:obj:`str`, optional): Место, с которого попали в контекст.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.ShotEvent`: Шот от Алисы или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/after-track'

        params = {
            'from': from_,
            'nextTrackId': next_track_id,
            'context': context,
            'contextItem': context_item,
            'types': types,
        }
        if prev_track_id is not None:
            params['prevTrackId'] = prev_track_id

        result = await self._request.get(url, params, *args, **kwargs)

        # TODO(MarshalX): судя по всему ручка ещё возвращает рекламу после треков для пользователей без подписки.
        #  https://github.com/MarshalX/yandex-music-api/issues/557
        if is_dict(result):
            return ShotEvent.de_json(result.get('shotEvent'), self)
        return None

    @log
    async def tracks_trailer(self, track_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[TrackTrailer]:
        """Получение трейлера трека.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackTrailer` | :obj:`None`: Трейлер трека или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/trailer'

        result = await self._request.get(url, *args, **kwargs)

        return TrackTrailer.de_json(result, self)

    @log
    async def tracks_full_info(self, track_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[TrackFullInfo]:
        """Получение полной информации о треке.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackFullInfo` | :obj:`None`: Полная информация о треке или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/full-info'

        result = await self._request.get(url, *args, **kwargs)

        return TrackFullInfo.de_json(result, self)

    @log
    async def tracks_file_info_batch(
        self,
        track_ids: Union[Sequence[Union[str, int]], int, str],
        quality: str = 'lossless',
        codecs: Optional[List[str]] = None,
        transport: str = 'raw',
        **kwargs: Any,
    ) -> Optional[FileInfoBatch]:
        """Получение информации о файлах нескольких треков одним запросом.

        Note:
            Аргументы работают так же, как в :meth:`tracks_file_info`.

        Args:
            track_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор трека или треков.
            quality (:obj:`str`, optional): Качество.
            codecs (:obj:`list` из :obj:`str`, optional): Допустимые кодеки. По умолчанию все известные.
            transport (:obj:`str`, optional): Способ доставки файлов.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FileInfoBatch` | :obj:`None`: Информация о файлах треков.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/get-file-info/batch'

        if codecs is None:
            codecs = FILE_INFO_CODECS

        joined_ids = ','.join(to_str_list(track_ids))
        sign = get_file_info_sign(joined_ids, quality, codecs, transport)
        params = {
            'ts': sign.timestamp,
            'trackIds': joined_ids,
            'quality': quality,
            'codecs': ','.join(codecs),
            'transports': transport,
            'sign': sign.value,
        }

        result = await self._request.get(
            url, params=params, headers={'X-Yandex-Music-Client': DESKTOP_CLIENT}, **kwargs
        )

        return FileInfoBatch.de_json(result, self)

    @log
    async def tracks_availability(
        self, track_ids: Union[Sequence[Union[str, int]], int, str], **kwargs: Any
    ) -> Optional[TracksAvailability]:
        """Проверка доступности треков.

        Args:
            track_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор трека или треков.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TracksAvailability` | :obj:`None`: Доступность треков или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/availability/tracks'

        params = {'trackIds': ','.join(to_str_list(track_ids))}

        result = await self._request.post(url, params=params, **kwargs)

        return TracksAvailability.de_json(result, self)

    @log
    async def plays(self, plays: Union[Play, Sequence[Play]], client_now: Optional[str] = None, **kwargs: Any) -> bool:
        """Отправка событий прослушивания.

        Note:
            Современная замена :meth:`play_audio`. Если у события нет `timestamp`, подставляется `client_now`.

        Args:
            plays (:obj:`yandex_music.Play` | :obj:`list` из :obj:`yandex_music.Play`): Событие или события.
            client_now (:obj:`str`, optional): Текущая дата и время клиента в формате ISO 8601.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`bool`: :obj:`True`, если запрос выполнен без исключения. Тело ответа не используется.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/plays'

        if client_now is None or client_now == '':
            client_now = utc_now_iso()

        events = [plays] if isinstance(plays, Play) else plays
        body = {'plays': [{'timestamp': client_now, **to_request_body(event)} for event in events]}

        _ = await self._request.post(url, params={'clientNow': client_now}, json=body, **kwargs)

        return True

    @log
    async def lyric_views(
        self, views: Union[LyricView, Sequence[LyricView]], **kwargs: Any
    ) -> Optional[LyricViewsStatus]:
        """Отправка просмотров текста трека.

        Args:
            views (:obj:`yandex_music.LyricView` | :obj:`list` из :obj:`yandex_music.LyricView`): Просмотр или список.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.LyricViewsStatus` | :obj:`None`: Результат отправки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/lyric-views'

        items = [views] if isinstance(views, LyricView) else views
        body = {'lyricViews': [to_request_body(view) for view in items]}

        result = await self._request.post(url, json=body, **kwargs)

        return LyricViewsStatus.de_json(result, self)

    @log
    async def tracks_file_info_v2(
        self,
        track_id: Union[str, int],
        quality: str = 'lossless',
        codecs: Optional[List[str]] = None,
        transport: str = 'raw',
        **kwargs: Any,
    ) -> Optional[FileDownloadInfo]:
        """Получение информации о файле трека через вторую версию маршрута.

        Note:
            Аргументы работают так же, как в :meth:`tracks_file_info`.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            quality (:obj:`str`, optional): Качество.
            codecs (:obj:`list` из :obj:`str`, optional): Допустимые кодеки. По умолчанию все известные.
            transport (:obj:`str`, optional): Способ доставки файла.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FileDownloadInfo` | :obj:`None`: Информация для загрузки файла.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/resources/v2/file-info'

        if codecs is None:
            codecs = FILE_INFO_CODECS

        sign = get_file_info_sign(track_id, quality, codecs, transport)
        params = {
            'ts': sign.timestamp,
            'trackId': track_id,
            'quality': quality,
            'codecs': ','.join(codecs),
            'transports': transport,
            'sign': sign.value,
        }

        result = await self._request.get(
            url, params=params, headers={'X-Yandex-Music-Client': DESKTOP_CLIENT}, **kwargs
        )

        return FileDownloadInfo.de_json(result, self)

    @log
    async def tracks_file_info_v2_batch(
        self,
        track_ids: Union[Sequence[Union[str, int]], int, str],
        quality: str = 'lossless',
        codecs: Optional[List[str]] = None,
        transport: str = 'raw',
        **kwargs: Any,
    ) -> Optional[FileInfoBatch]:
        """Получение информации о файлах нескольких треков через вторую версию маршрута.

        Note:
            Аргументы работают так же, как в :meth:`tracks_file_info`.

        Args:
            track_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор трека или треков.
            quality (:obj:`str`, optional): Качество.
            codecs (:obj:`list` из :obj:`str`, optional): Допустимые кодеки. По умолчанию все известные.
            transport (:obj:`str`, optional): Способ доставки файлов.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.FileInfoBatch` | :obj:`None`: Информация о файлах треков.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/resources/v2/file-info/batch'

        if codecs is None:
            codecs = FILE_INFO_CODECS

        joined_ids = ','.join(to_str_list(track_ids))
        sign = get_file_info_sign(joined_ids, quality, codecs, transport)
        params = {
            'ts': sign.timestamp,
            'trackIds': joined_ids,
            'quality': quality,
            'codecs': ','.join(codecs),
            'transports': transport,
            'sign': sign.value,
        }

        result = await self._request.get(
            url, params=params, headers={'X-Yandex-Music-Client': DESKTOP_CLIENT}, **kwargs
        )

        return FileInfoBatch.de_json(result, self)

    @log
    async def tracks_availability_sync(
        self, tracks: Sequence[TrackAvailability], **kwargs: Any
    ) -> Optional[TracksAvailability]:
        """Сверка известной доступности треков с сервером.

        Args:
            tracks (:obj:`list` из :obj:`yandex_music.TrackAvailability`): Треки и их известная доступность.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TracksAvailability` | :obj:`None`: Доступность треков или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/availability/tracks/sync'

        body = {'tracks': [to_request_body(track) for track in tracks]}

        result = await self._request.post(url, json=body, **kwargs)

        return TracksAvailability.de_json(result, self)

    @log
    async def track_v2(self, track_id: Union[str, int], *args: Any, **kwargs: Any) -> Optional[TrackV2]:
        """Получение трека в сокращённом виде.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackV2` | :obj:`None`: Трек или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/v2/tracks/{track_id}'

        result = await self._request.get(url, *args, **kwargs)

        return TrackV2.de_json(result, self)

    @log
    async def tracks_v2(
        self, track_ids: Union[Sequence[Union[str, int]], int, str], **kwargs: Any
    ) -> Optional[TracksV2]:
        """Получение треков в сокращённом виде.

        Note:
            Ненайденные треки перечислены в поле `errors` ответа.

        Args:
            track_ids (:obj:`str` | :obj:`int` | :obj:`list` из :obj:`str` | :obj:`list` из :obj:`int`): Уникальный
                идентификатор трека или треков.
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TracksV2` | :obj:`None`: Треки или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/v2/tracks/get-batch'

        body = {'trackIds': to_str_list(track_ids)}

        result = await self._request.put(url, json=body, **kwargs)

        return TracksV2.de_json(result, self)

    @log
    async def tracks_similar_entities(
        self, track_id: Union[str, int], *args: Any, **kwargs: Any
    ) -> Optional[TrackSimilarEntities]:
        """Получение похожих сущностей для трека.

        Args:
            track_id (:obj:`str` | :obj:`int`): Уникальный идентификатор трека.
            *args: Произвольные аргументы (будут переданы в запрос).
            **kwargs: Произвольные именованные аргументы (будут переданы в запрос).

        Returns:
            :obj:`yandex_music.TrackSimilarEntities` | :obj:`None`: Похожие сущности или :obj:`None`.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        url = f'{self.base_url}/tracks/{track_id}/similar-entities'

        result = await self._request.get(url, *args, **kwargs)

        return TrackSimilarEntities.de_json(result, self)

    # camelCase псевдонимы

    #: Псевдоним для :attr:`tracks_download_info`
    tracksDownloadInfo = tracks_download_info
    #: Псевдоним для :attr:`tracks_file_info`
    tracksFileInfo = tracks_file_info
    #: Псевдоним для :attr:`track_supplement`
    trackSupplement = track_supplement
    #: Псевдоним для :attr:`tracks_lyrics`
    tracksLyrics = tracks_lyrics
    #: Псевдоним для :attr:`tracks_similar`
    tracksSimilar = tracks_similar
    #: Псевдоним для :attr:`play_audio`
    playAudio = play_audio
    #: Псевдоним для :attr:`after_track`
    afterTrack = after_track
    #: Псевдоним для :attr:`tracks_trailer`
    tracksTrailer = tracks_trailer
    #: Псевдоним для :attr:`tracks_full_info`
    tracksFullInfo = tracks_full_info
    #: Псевдоним для :attr:`tracks_file_info_batch`
    tracksFileInfoBatch = tracks_file_info_batch
    #: Псевдоним для :attr:`tracks_availability`
    tracksAvailability = tracks_availability
    #: Псевдоним для :attr:`lyric_views`
    lyricViews = lyric_views
    #: Псевдоним для :attr:`tracks_file_info_v2`
    tracksFileInfoV2 = tracks_file_info_v2
    #: Псевдоним для :attr:`tracks_file_info_v2_batch`
    tracksFileInfoV2Batch = tracks_file_info_v2_batch
    #: Псевдоним для :attr:`tracks_availability_sync`
    tracksAvailabilitySync = tracks_availability_sync
    #: Псевдоним для :attr:`track_v2`
    trackV2 = track_v2
    #: Псевдоним для :attr:`tracks_v2`
    tracksV2 = tracks_v2
    #: Псевдоним для :attr:`tracks_similar_entities`
    tracksSimilarEntities = tracks_similar_entities
