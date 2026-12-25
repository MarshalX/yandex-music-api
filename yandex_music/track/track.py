from dataclasses import field
from typing import TYPE_CHECKING, Any, List, Optional, Union

from yandex_music import YandexMusicModel
from yandex_music.exceptions import InvalidBitrateError
from yandex_music.utils import model
from yandex_music.utils.request_base import default_timeout

if TYPE_CHECKING:
    from yandex_music import (
        R128,
        Album,
        Artist,
        Chart,
        ClientType,
        ContentRestrictions,
        Cover,
        CoverDerivedColors,
        DownloadInfo,
        FileDownloadInfo,
        FileInfo,
        LyricsInfo,
        Major,
        MetaData,
        Normalization,
        PoetryLoverMatch,
        Supplement,
        TrackLyrics,
        User,
    )
    from yandex_music.track.fade import Fade
    from yandex_music.track.smart_preview_params import SmartPreviewParams
    from yandex_music.utils.request_base import TimeoutType

FILE_INFO_QUALITIES = {('mp3', 192): 'nq', ('mp3', 320): 'hq'}


@model
class Track(YandexMusicModel):
    """Класс, представляющий трек.

    Note:
        Известные значения поля `content_warning`: `explicit`.

        Известные значения поля `type`: `music`.

        Известные значения поля `track_sharing_flag`: `VIDEO_ALLOWED`, `COVER_ONLY`.

        Известные значения поля `track_source`: `OWN`, `OWN_REPLACED_TO_UGC`.

        Известные значения поля `available_for_options`: `bookmate`.

        Поля `can_publish`, `state`, `desired_visibility`, `filename`, `user_info` доступны только у треков что были
        загружены пользователем.

        Обычно у подкастов поле `remember_position == True`, а у треков `remember_position == False`.

        Полное описание можно получить используя :func:`Track.get_supplement`.

    Attributes:
        id (:obj:`int` | :obj:`str`): Уникальный идентификатор.
        title (:obj:`str`, optional): Название.
        available (:obj:`bool`, optional): Доступен ли для прослушивания.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        albums (:obj:`list` из :obj:`yandex_music.Album`, optional): Альбомы.
        available_for_premium_users (:obj:`bool`, optional): Доступен ли для пользователей с подпиской.
        lyrics_available (:obj:`bool`, optional): Доступен ли текст песни.
        poetry_lover_matches (:obj:`list` из :obj:`yandex_music.PoetryLoverMatch`, optional): Список слов TODO.
        best (:obj:`bool`, optional): Лучшей ли трек TODO.
        real_id (:obj:`int` | :obj:`str`, optional): TODO.
        og_image (:obj:`str`, optional): Ссылка на превью Open Graph.
        type (:obj:`str`, optional): Тип.
        cover_uri (:obj:`str`, optional): Ссылка на изображение с обложкой.
        major (:obj:`yandex_music.Major`, optional): Мейджор-лейбл.
        duration_ms (:obj:`int`, optional): Длительность трека в миллисекундах.
        storage_dir (:obj:`str`, optional): В какой папке на сервере хранится файл TODO.
        file_size (:obj:`int`, optional): Размер файла. TODO добавить единицу измерения.
        substituted (:obj:`yandex_music.Track`, optional): Замещённый трек.
        matched_track (:obj:`yandex_music.Track`, optional): Соответствующий трек TODO.
        normalization (:obj:`list` из :obj:`yandex_music.Normalization`, optional): Значения для нормализации трека.
        error (:obj:`str`, optional): Сообщение об ошибке.
        can_publish (:obj:`bool`, optional): Может ли быть опубликован.
        state (:obj:`str`, optional): Состояние, например, playable.
        desired_visibility (:obj:`str`, optional): Видимость трека.
        filename (:obj:`str`, optional): Название файла.
        user_info (:obj:`yandex_music.User`, optional): Информация о пользователе, который загрузил трек.
        meta_data (:obj:`yandex_music.MetaData`, optional): Информация о метаданных трека.
        regions (:obj:`list` из :obj:`str`, optional): Регион TODO.
        available_as_rbt (:obj:`bool`, optional): TODO.
        content_warning (:obj:`str`, optional): Тип откровенного контента.
        explicit (:obj:`bool`, optional): Содержит ли откровенный контент.
        preview_duration_ms (:obj:`int`, optional): TODO.
        available_full_without_permission (:obj:`bool`, optional): Доступен ли без подписки.
        version (:obj:`str`, optional): Версия.
        remember_position (:obj:`bool`, optional): Если :obj:`True`, то запоминается последняя позиция прослушивания,
            иначе позиция не запоминается.
        background_video_uri (:obj:`str`, optional): Ссылка на видеошот.
        short_description (:obj:`str`, optional): Краткое описание эпизода подкаста.
        is_suitable_for_children (:obj:`bool`, optional): Подходит ли для детей TODO.
        track_source (:obj:`str`, optional): Источник трека.
        available_for_options (:obj:`list` из :obj:`str`, optional): Возможные опции для трека.
        r128 (:obj:`yandex_music.R128`, optional): Параметры нормализации громкости трека
            в соответствии с рекомендацией EBU R 128.
        lyrics_info (:obj:`yandex_music.LyricsInfo`, optional): Данные о наличии текстов трека.
        track_sharing_flag (:obj:`str`, optional): TODO.
        derived_colors (:obj:`yandex_music.CoverDerivedColors`, optional): Производные цвета обложки трека.
        fade (:obj:`yandex_music.Fade`, optional): Параметры затухания трека.
        smart_preview_params (:obj:`yandex_music.SmartPreviewParams`, optional): Параметры умного превью трека.
        special_audio_resources (:obj:`list` из :obj:`str`, optional): Специальные аудиоресурсы.
        disclaimers (:obj:`list` из :obj:`str`, optional): Список дисклеймеров.
        background_video_id (:obj:`str`, optional): Уникальный идентификатор видеошота.
        player_id (:obj:`str`, optional): Идентификатор плеера видеошота.
        mix_fade (:obj:`yandex_music.Fade`, optional): Параметры затухания трека при сведении в радио.
        chart (:obj:`yandex_music.Chart`, optional): Позиция в чарте.
        clip_ids (:obj:`list` из :obj:`int`): Уникальные идентификаторы клипов.
        isrc (:obj:`str`, optional): Международный стандартный код записи (ISRC).
        ugc_artist_name (:obj:`str`, optional): Имя исполнителя пользовательского трека.
        podcast_episode_type (:obj:`str`, optional): Тип выпуска подкаста (например, `full`).
        pub_date (:obj:`str`, optional): Дата публикации выпуска подкаста.
        cutout_cover (:obj:`yandex_music.Cover`, optional): Вырезанная обложка.
        content_restrictions (:obj:`yandex_music.ContentRestrictions`, optional): Ограничения контента.
        client (:obj:`yandex_music.Client`): Клиент Yandex Music.
    """

    id: Union[str, int]
    title: Optional[str] = None
    available: Optional[bool] = None
    artists: List['Artist'] = field(default_factory=list)
    albums: List['Album'] = field(default_factory=list)
    available_for_premium_users: Optional[bool] = None
    lyrics_available: Optional[bool] = None
    poetry_lover_matches: List['PoetryLoverMatch'] = field(default_factory=list)
    best: Optional[bool] = None
    real_id: Optional[Union[str, int]] = None
    og_image: Optional[str] = None
    type: Optional[str] = None
    cover_uri: Optional[str] = None
    major: Optional['Major'] = None
    duration_ms: Optional[int] = None
    storage_dir: Optional[str] = None
    file_size: Optional[int] = None
    substituted: Optional['Track'] = None
    matched_track: Optional['Track'] = None
    normalization: Optional['Normalization'] = None
    error: Optional[str] = None
    can_publish: Optional[bool] = None
    state: Optional[str] = None
    desired_visibility: Optional[str] = None
    filename: Optional[str] = None
    user_info: Optional['User'] = None
    meta_data: Optional['MetaData'] = None
    regions: Optional[List[str]] = None
    available_as_rbt: Optional[bool] = None
    content_warning: Optional[str] = None
    explicit: Optional[bool] = None
    preview_duration_ms: Optional[int] = None
    available_full_without_permission: Optional[bool] = None
    version: Optional[str] = None
    remember_position: Optional[bool] = None
    background_video_uri: Optional[str] = None
    short_description: Optional[str] = None
    is_suitable_for_children: Optional[bool] = None
    track_source: Optional[str] = None
    available_for_options: Optional[List[str]] = None
    r128: Optional['R128'] = None
    lyrics_info: Optional['LyricsInfo'] = None
    track_sharing_flag: Optional[str] = None
    derived_colors: Optional['CoverDerivedColors'] = None
    fade: Optional['Fade'] = None
    smart_preview_params: Optional['SmartPreviewParams'] = None
    special_audio_resources: Optional[List[str]] = None
    disclaimers: Optional[List[str]] = None
    background_video_id: Optional[str] = None
    player_id: Optional[str] = None
    mix_fade: Optional['Fade'] = None
    chart: Optional['Chart'] = None
    clip_ids: List[int] = field(default_factory=list)
    isrc: Optional[str] = None
    ugc_artist_name: Optional[str] = None
    podcast_episode_type: Optional[str] = None
    pub_date: Optional[str] = None
    cutout_cover: Optional['Cover'] = None
    content_restrictions: Optional['ContentRestrictions'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self.download_info: Optional[List[DownloadInfo]] = None
        self._id_attrs = (self.id,)

    def get_download_info(self, get_direct_links: bool = False, **kwargs: Any) -> List['DownloadInfo']:
        """Сокращение.

        Сокращение для::

            client.tracks_download_info(self.track_id, get_direct_links)
        """
        assert self.valid_client(self.client)
        self.download_info = self.client.tracks_download_info(self.track_id, get_direct_links, **kwargs)
        return self.download_info

    async def get_download_info_async(self, get_direct_links: bool = False, **kwargs: Any) -> List['DownloadInfo']:
        """Сокращение.

        Сокращение для::

            await client.tracks_download_info(self.track_id, get_direct_links)
        """
        assert self.valid_async_client(self.client)
        self.download_info = await self.client.tracks_download_info(self.track_id, get_direct_links, **kwargs)
        return self.download_info

    def get_file_info(
        self, quality: str = 'lossless', codecs: Optional[List[str]] = None, transport: str = 'raw', **kwargs: Any
    ) -> Optional['FileInfo']:
        """Сокращение.

        Сокращение для::

            client.tracks_file_info(self.track_id, quality, codecs, transport, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.tracks_file_info(self.track_id, quality, codecs, transport, **kwargs)

    async def get_file_info_async(
        self, quality: str = 'lossless', codecs: Optional[List[str]] = None, transport: str = 'raw', **kwargs: Any
    ) -> Optional['FileInfo']:
        """Сокращение.

        Сокращение для::

            await client.tracks_file_info(self.track_id, quality, codecs, transport, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.tracks_file_info(self.track_id, quality, codecs, transport, **kwargs)

    def get_supplement(self, *args: Any, **kwargs: Any) -> Optional['Supplement']:
        """Сокращение.

        Сокращение для::

            client.track_supplement(track.id, *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.track_supplement(self.id, *args, **kwargs)

    async def get_supplement_async(self, *args: Any, **kwargs: Any) -> Optional['Supplement']:
        """Сокращение.

        Сокращение для::

            await client.track_supplement(track.id, *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.track_supplement(self.id, *args, **kwargs)

    def get_lyrics(self, *args: Any, **kwargs: Any) -> Optional['TrackLyrics']:
        """Сокращение.

        Сокращение для::

            client.tracks_lyrics(track.id, *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.tracks_lyrics(self.id, *args, **kwargs)

    async def get_lyrics_async(self, *args: Any, **kwargs: Any) -> Optional['TrackLyrics']:
        """Сокращение.

        Сокращение для::

            client.tracks_lyrics(track.id, *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.tracks_lyrics(self.id, *args, **kwargs)

    def get_cover_url(self, size: str = '200x200') -> str:
        """Возвращает URL обложки.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`str`: URL обложки.
        """
        assert isinstance(self.cover_uri, str)
        return f'https://{self.cover_uri.replace("%%", size)}'

    def get_og_image_url(self, size: str = '200x200') -> str:
        """Возвращает URL OG обложки.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`str`: URL обложки.
        """
        assert isinstance(self.og_image, str)
        return f'https://{self.og_image.replace("%%", size)}'

    def download_cover(self, filename: str, size: str = '200x200') -> None:
        """Загрузка обложки.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_client(self.client)
        self.client.request.download(self.get_cover_url(size), filename)

    async def download_cover_async(self, filename: str, size: str = '200x200') -> None:
        """Загрузка обложки.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_async_client(self.client)
        await self.client.request.download(self.get_cover_url(size), filename)

    def download_og_image(self, filename: str, size: str = '200x200') -> None:
        """Загрузка обложки.

        Предпочтительнее использовать `self.download_cover()`.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_client(self.client)
        self.client.request.download(self.get_og_image_url(size), filename)

    async def download_og_image_async(self, filename: str, size: str = '200x200') -> None:
        """Загрузка обложки.

        Предпочтительнее использовать `self.download_cover_async()`.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            size (:obj:`str`, optional): Размер обложки.
        """
        assert self.valid_async_client(self.client)
        await self.client.request.download(self.get_og_image_url(size), filename)

    def download_cover_bytes(self, size: str = '200x200') -> bytes:
        """Загрузка обложки и возврат в виде байтов.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Обложка в виде байтов.
        """
        assert self.valid_client(self.client)
        return self.client.request.retrieve(self.get_cover_url(size))

    async def download_cover_bytes_async(self, size: str = '200x200') -> bytes:
        """Загрузка обложки и возврат в виде байтов.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Обложка в виде байтов.
        """
        assert self.valid_async_client(self.client)
        return await self.client.request.retrieve(self.get_cover_url(size))

    def download_og_image_bytes(self, size: str = '200x200') -> bytes:
        """Загрузка обложки и возврат в виде байтов.

        Предпочтительнее использовать `self.download_cover()`.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Обложка в виде байтов.
        """
        assert self.valid_client(self.client)
        return self.client.request.retrieve(self.get_og_image_url(size))

    async def download_og_image_bytes_async(self, size: str = '200x200') -> bytes:
        """Загрузка обложки и возврат в виде байтов.

        Предпочтительнее использовать `self.download_cover_async()`.

        Args:
            size (:obj:`str`, optional): Размер обложки.

        Returns:
            :obj:`bytes`: Обложка в виде байтов.
        """
        assert self.valid_async_client(self.client)
        return await self.client.request.retrieve(self.get_og_image_url(size))

    def get_specific_download_info(
        self, codec: str, bitrate_in_kbps: int, timeout: 'TimeoutType' = default_timeout
    ) -> Optional['DownloadInfo']:
        """Возвращает вариант загрузки по критериям.

        Args:
            codec (:obj:`str`, optional): Кодек из доступных в `self.download_info`.
            bitrate_in_kbps (:obj:`int`, optional): Битрейт из доступных в `self.download_info` для данного кодека.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания ответа сервера в секундах, если информацию
                о загрузке нужно запросить. По умолчанию используется значение клиента.

        Returns:
            :obj:`yandex_music.DownloadInfo` | :obj:`None`: Вариант загрузки трека или :obj:`None`.
        """
        if self.download_info is None:
            self.download_info = self.get_download_info(timeout=timeout)

        for info in self.download_info:
            if info.codec == codec and info.bitrate_in_kbps == bitrate_in_kbps:
                return info
        return None

    async def get_specific_download_info_async(
        self, codec: str, bitrate_in_kbps: int, timeout: 'TimeoutType' = default_timeout
    ) -> Optional['DownloadInfo']:
        """Возвращает вариант загрузки по критериям.

        Args:
            codec (:obj:`str`, optional): Кодек из доступных в `self.download_info`.
            bitrate_in_kbps (:obj:`int`, optional): Битрейт из доступных в `self.download_info` для данного кодека.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания ответа сервера в секундах, если информацию
                о загрузке нужно запросить. По умолчанию используется значение клиента.

        Returns:
            :obj:`yandex_music.DownloadInfo` | :obj:`None`: Вариант загрузки трека или :obj:`None`.
        """
        if self.download_info is None:
            self.download_info = await self.get_download_info_async(timeout=timeout)

        for info in self.download_info:
            if info.codec == codec and info.bitrate_in_kbps == bitrate_in_kbps:
                return info
        return None

    def _get_file_info_quality(self, codec: str, bitrate_in_kbps: int) -> Optional[str]:
        if self.client is None or self.client.token is None or self.client.token == '':
            return None

        return FILE_INFO_QUALITIES.get((codec, bitrate_in_kbps))

    def _get_download_source(
        self, codec: str, bitrate_in_kbps: int, timeout: 'TimeoutType'
    ) -> Union['DownloadInfo', 'FileDownloadInfo']:
        quality = self._get_file_info_quality(codec, bitrate_in_kbps)
        if quality is not None:
            file_info = self.get_file_info(quality, [codec], timeout=timeout)
            info = file_info.download_info if file_info is not None else None
            if info is not None and (info.codec, info.bitrate) == (codec, bitrate_in_kbps):
                return info
        else:
            legacy_info = self.get_specific_download_info(codec, bitrate_in_kbps, timeout)
            if legacy_info is not None:
                return legacy_info

        raise InvalidBitrateError(f'Unavailable codec and bitrate: {codec}, {bitrate_in_kbps} kbps')

    async def _get_download_source_async(
        self, codec: str, bitrate_in_kbps: int, timeout: 'TimeoutType'
    ) -> Union['DownloadInfo', 'FileDownloadInfo']:
        quality = self._get_file_info_quality(codec, bitrate_in_kbps)
        if quality is not None:
            file_info = await self.get_file_info_async(quality, [codec], timeout=timeout)
            info = file_info.download_info if file_info is not None else None
            if info is not None and (info.codec, info.bitrate) == (codec, bitrate_in_kbps):
                return info
        else:
            legacy_info = await self.get_specific_download_info_async(codec, bitrate_in_kbps, timeout)
            if legacy_info is not None:
                return legacy_info

        raise InvalidBitrateError(f'Unavailable codec and bitrate: {codec}, {bitrate_in_kbps} kbps')

    def download(
        self, filename: str, codec: str = 'mp3', bitrate_in_kbps: int = 192, timeout: 'TimeoutType' = default_timeout
    ) -> None:
        """Загрузка трека.

        Note:
            Известные значения `codec`: `mp3`, `aac`.

            Известные значения `bitrate_in_kbps`: `64`, `128`, `192`, `320`.

            С токеном MP3 в 192 и 320 кбит/с загружается через :meth:`get_file_info`. В остальных случаях
            используется :meth:`get_specific_download_info`.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            codec (:obj:`str`, optional): Кодек.
            bitrate_in_kbps (:obj:`int`, optional): Битрейт в кбит/с.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания ответа сервера в секундах для каждого
                запроса загрузки (информация о загрузке, прямая ссылка, сам файл). Ограничивает ожидание
                соединения и каждой порции данных, а не всю загрузку. По умолчанию используется значение клиента.

        Raises:
            :class:`yandex_music.exceptions.InvalidBitrateError`: Если у трека нет такого сочетания
                кодека и битрейта.
        """
        info = self._get_download_source(codec, bitrate_in_kbps, timeout)
        info.download(filename, timeout)

    async def download_async(
        self, filename: str, codec: str = 'mp3', bitrate_in_kbps: int = 192, timeout: 'TimeoutType' = default_timeout
    ) -> None:
        """Загрузка трека.

        Note:
            Известные значения `codec`: `mp3`, `aac`.

            Известные значения `bitrate_in_kbps`: `64`, `128`, `192`, `320`.

            С токеном MP3 в 192 и 320 кбит/с загружается через :meth:`get_file_info`. В остальных случаях
            используется :meth:`get_specific_download_info`.

        Args:
            filename (:obj:`str`): Путь для сохранения файла с названием и расширением.
            codec (:obj:`str`, optional): Кодек.
            bitrate_in_kbps (:obj:`int`, optional): Битрейт в кбит/с.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания в секундах для каждого запроса загрузки
                (информация о загрузке, прямая ссылка, сам файл). Ограничивает всё время запроса целиком,
                включая загрузку файла. По умолчанию используется значение клиента.

        Raises:
            :class:`yandex_music.exceptions.InvalidBitrateError`: Если у трека нет такого сочетания
                кодека и битрейта.
        """
        info = await self._get_download_source_async(codec, bitrate_in_kbps, timeout)
        await info.download_async(filename, timeout)

    def download_bytes(
        self, codec: str = 'mp3', bitrate_in_kbps: int = 192, timeout: 'TimeoutType' = default_timeout
    ) -> bytes:
        """Загрузка трека и возврат в виде байтов.

        Note:
            Известные значения `codec`: `mp3`, `aac`.

            Известные значения `bitrate_in_kbps`: `64`, `128`, `192`, `320`.

            С токеном MP3 в 192 и 320 кбит/с загружается через :meth:`get_file_info`. В остальных случаях
            используется :meth:`get_specific_download_info`.

        Args:
            codec (:obj:`str`, optional): Кодек.
            bitrate_in_kbps (:obj:`int`, optional): Битрейт в кбит/с.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания ответа сервера в секундах для каждого
                запроса загрузки (информация о загрузке, прямая ссылка, сам файл). Ограничивает ожидание
                соединения и каждой порции данных, а не всю загрузку. По умолчанию используется значение клиента.

        Raises:
            :class:`yandex_music.exceptions.InvalidBitrateError`: Если у трека нет такого сочетания
                кодека и битрейта.

        Returns:
            :obj:`bytes`: Трек в виде байтов.
        """
        info = self._get_download_source(codec, bitrate_in_kbps, timeout)
        return info.download_bytes(timeout)

    async def download_bytes_async(
        self, codec: str = 'mp3', bitrate_in_kbps: int = 192, timeout: 'TimeoutType' = default_timeout
    ) -> bytes:
        """Загрузка трека и возврат в виде байтов.

        Note:
            Известные значения `codec`: `mp3`, `aac`.

            Известные значения `bitrate_in_kbps`: `64`, `128`, `192`, `320`.

            С токеном MP3 в 192 и 320 кбит/с загружается через :meth:`get_file_info`. В остальных случаях
            используется :meth:`get_specific_download_info`.

        Args:
            codec (:obj:`str`, optional): Кодек.
            bitrate_in_kbps (:obj:`int`, optional): Битрейт в кбит/с.
            timeout (:obj:`int` | :obj:`float`, optional): Время ожидания в секундах для каждого запроса загрузки
                (информация о загрузке, прямая ссылка, сам файл). Ограничивает всё время запроса целиком,
                включая загрузку файла. По умолчанию используется значение клиента.

        Raises:
            :class:`yandex_music.exceptions.InvalidBitrateError`: Если у трека нет такого сочетания
                кодека и битрейта.

        Returns:
            :obj:`bytes`: Трек в виде байтов.
        """
        info = await self._get_download_source_async(codec, bitrate_in_kbps, timeout)
        return await info.download_bytes_async(timeout)

    def like(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            client.users_likes_tracks_add(track.id, user.id, *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.users_likes_tracks_add(self.track_id, self.client.account_uid, *args, **kwargs)

    async def like_async(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            await client.users_likes_tracks_add(track.id, user.id, *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.users_likes_tracks_add(self.track_id, self.client.account_uid, *args, **kwargs)

    def dislike(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            client.users_likes_tracks_remove(track.id, user.id *args, **kwargs)
        """
        assert self.valid_client(self.client)
        return self.client.users_likes_tracks_remove(self.track_id, self.client.account_uid, *args, **kwargs)

    async def dislike_async(self, *args: Any, **kwargs: Any) -> bool:
        """Сокращение.

        Сокращение для::

            await client.users_likes_tracks_remove(track.id, user.id *args, **kwargs)
        """
        assert self.valid_async_client(self.client)
        return await self.client.users_likes_tracks_remove(self.track_id, self.client.account_uid, *args, **kwargs)

    def artists_name(self) -> List[str]:
        """Получает имена всех исполнителей.

        Returns:
              :obj:`list` из :obj:`str`: Имена исполнителей.
        """
        return [i.name for i in self.artists if i.name is not None and i.name != '']

    @property
    def track_id(self) -> str:
        """:obj:`str`: Уникальный идентификатор трека состоящий из его номера и номера альбома или просто из номера."""
        if len(self.albums) > 0:
            return f'{self.id}:{self.albums[0].id}'
        return f'{self.id}'

    # camelCase псевдонимы

    #: Псевдоним для :attr:`get_download_info`
    getDownloadInfo = get_download_info
    #: Псевдоним для :attr:`get_download_info_async`
    getDownloadInfoAsync = get_download_info_async
    #: Псевдоним для :attr:`get_file_info`
    getFileInfo = get_file_info
    #: Псевдоним для :attr:`get_file_info_async`
    getFileInfoAsync = get_file_info_async
    #: Псевдоним для :attr:`get_supplement`
    getSupplement = get_supplement
    #: Псевдоним для :attr:`get_supplement_async`
    getSupplementAsync = get_supplement_async
    #: Псевдоним для :attr:`get_lyrics`
    getLyrics = get_lyrics
    #: Псевдоним для :attr:`get_lyrics_async`
    getLyricsAsync = get_lyrics_async
    #: Псевдоним для :attr:`get_cover_url`
    getCoverUrl = get_cover_url
    #: Псевдоним для :attr:`get_og_image_url`
    getOgImageUrl = get_og_image_url
    #: Псевдоним для :attr:`download_cover`
    downloadCover = download_cover
    #: Псевдоним для :attr:`download_cover_async`
    downloadCoverAsync = download_cover_async
    #: Псевдоним для :attr:`download_og_image`
    downloadOgImage = download_og_image
    #: Псевдоним для :attr:`download_og_image_async`
    downloadOgImageAsync = download_og_image_async
    #: Псевдоним для :attr:`download_cover_bytes`
    downloadCoverBytes = download_cover_bytes
    #: Псевдоним для :attr:`download_cover_bytes_async`
    downloadCoverBytesAsync = download_cover_bytes_async
    #: Псевдоним для :attr:`download_og_image_bytes`
    downloadOgImageBytes = download_og_image_bytes
    #: Псевдоним для :attr:`download_og_image_bytes_async`
    downloadOgImageBytesAsync = download_og_image_bytes_async
    #: Псевдоним для :attr:`get_specific_download_info`
    getSpecificDownloadInfo = get_specific_download_info
    #: Псевдоним для :attr:`get_specific_download_info_async`
    getSpecificDownloadInfoAsync = get_specific_download_info_async
    #: Псевдоним для :attr:`download_async`
    downloadAsync = download_async
    #: Псевдоним для :attr:`download_bytes`
    downloadBytes = download_bytes
    #: Псевдоним для :attr:`download_bytes_async`
    downloadBytesAsync = download_bytes_async
    #: Псевдоним для :attr:`like_async`
    likeAsync = like_async
    #: Псевдоним для :attr:`dislike_async`
    dislikeAsync = dislike_async
    #: Псевдоним для :attr:`artists_name`
    artistsName = artists_name
    #: Псевдоним для :attr:`track_id`
    trackId = track_id
