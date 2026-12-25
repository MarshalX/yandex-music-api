"""Асинхронный сборщик очередей."""

from typing import Dict, List, Optional, Sequence

from typing_extensions import override

from yandex_music import ClientAsync, Playlist, Track
from yandex_music.exceptions import YnisonError, YnisonUnsupportedError
from yandex_music.ynison._sources.collection import (
    ARTIST_PAGE_SIZE,
    check_loaded_tracks,
    get_album_tracks,
    get_missing_track_ids,
    make_item,
    make_items,
    make_playlist_items,
    make_queue,
    make_track_batches,
    split_playlist_id,
)
from yandex_music.ynison._sources.wave import check_wave_start, get_history, make_wave_queue
from yandex_music.ynison.playback import (
    Queue,
    QueueItem,
    QueueProviderAsync,
    Source,
    SourceType,
    StartOptions,
)
from yandex_music.ynison.wave_queue_source_async import WaveQueueSourceAsync


class QueueBuilderAsync(QueueProviderAsync):
    """Асинхронный сборщик очередей: превращает альбом, плейлист, артиста, похожие треки или волну в очередь.

    Передайте его плееру или пульту, чтобы работали метод `start` и продолжение волны.

    Note:
        Недоступные треки пропускаются. Запуск волны создаёт сессию радио в аккаунте.

        Подкасты и книги собираются как обычные альбомы: в том порядке, в котором их вернул сервер,
        и с начала. Сохранённая позиция и порядок сортировки из ответа не учитываются. Выпуск и позицию
        можно задать в :class:`yandex_music.ynison.playback.StartOptions`.

        Нейромузыка, FM-радио, видеоклипы и фильтр плейлиста не поддерживаются.

    Пример:
        >>> builder = QueueBuilderAsync(ClientAsync(token))
        >>> player = YnisonPlayerAsync(token, handler, device, queue_provider=builder)
        >>> await player.start(Source.album('12345'))
    """

    def __init__(self, client: ClientAsync) -> None:
        """Создаёт сборщик.

        Args:
            client: Клиент Yandex Music.
        """
        self._client = client
        self._wave = WaveQueueSourceAsync(client)

    @override
    async def build(self, source: Source, options: Optional[StartOptions] = None) -> Queue:
        """Собирает очередь из источника.

        Args:
            source: Источник.
            options: Настройки запуска. Без индекса очередь начинается с первого трека, а с перемешиванием
                со случайного.

        Returns:
            :obj:`yandex_music.ynison.playback.Queue`: Готовая очередь.

        Raises:
            :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если источник не поддерживается.
            :class:`yandex_music.exceptions.YnisonError`: Если источника нет, слушать нечего или индекс неверный.
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        options = options if options is not None else StartOptions()

        if source.type is SourceType.WAVE:
            return await self._build_wave(source, options)

        return make_queue(source, options, await self._load_items(source))

    @override
    async def extend(self, queue: Queue) -> Sequence[QueueItem]:
        """Получает следующие рекомендации волны, см. :meth:`yandex_music.ynison.WaveQueueSourceAsync.extend`.

        Args:
            queue: Текущая очередь.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem`: Новые рекомендации без повторов.

        Raises:
            :class:`yandex_music.exceptions.YandexMusicError`: Базовое исключение библиотеки.
        """
        return await self._wave.extend(queue)

    async def _build_wave(self, source: Source, options: StartOptions) -> Queue:
        check_wave_start(source, options)

        history = get_history((*options.items, *options.recommended))
        session = await self._client.rotor_session_new(
            list(source.seeds), queue=history, include_tracks_in_response=True
        )

        return make_wave_queue(source, options, session)

    async def _load_items(self, source: Source) -> List[Optional[QueueItem]]:
        if source.type is SourceType.ALBUM:
            return await self._load_album(source)
        if source.type is SourceType.PLAYLIST:
            return await self._load_playlist(source)
        if source.type is SourceType.ARTIST:
            return await self._load_artist(source)
        if source.type is SourceType.SIMILAR_TRACKS:
            return await self._load_similar_tracks(source)

        raise YnisonUnsupportedError(f'Очередь из источника {source.type.value} собрать нельзя')

    async def _load_album(self, source: Source) -> List[Optional[QueueItem]]:
        album = await self._client.albums_with_tracks(source.id)
        if album is None:
            raise YnisonError(f'Альбом {source.id} не найден')

        return [make_item(track) for track in get_album_tracks(album)]

    async def _load_playlist(self, source: Source) -> List[Optional[QueueItem]]:
        if source.filter_id is not None and source.filter_id != '':
            raise YnisonUnsupportedError('Фильтр плейлиста не поддерживается')

        playlist = await self._fetch_playlist(source.id)
        loaded = await self._fetch_tracks(get_missing_track_ids(playlist))

        return make_playlist_items(playlist, loaded)

    async def _load_artist(self, source: Source) -> List[Optional[QueueItem]]:
        track_ids: Dict[str, None] = {}
        page_ids = await self._client.artists_track_ids(source.id, page_size=ARTIST_PAGE_SIZE)
        page = 0

        while any(track_id not in track_ids for track_id in page_ids):
            track_ids.update(dict.fromkeys(page_ids))
            page += 1
            page_ids = await self._client.artists_track_ids(source.id, page, ARTIST_PAGE_SIZE)

        return make_items(list(track_ids), await self._fetch_tracks(list(track_ids)))

    async def _load_similar_tracks(self, source: Source) -> List[Optional[QueueItem]]:
        similar = await self._client.tracks_similar(source.id)
        if similar is None:
            raise YnisonError(f'Похожие треки для {source.id} не найдены')

        return [make_item(track) for track in similar.similar_tracks]

    async def _fetch_playlist(self, playlist_id: str) -> Playlist:
        owned = split_playlist_id(playlist_id)

        if owned is None:
            playlist = await self._client.playlist(playlist_id)
        else:
            owner, kind = owned
            playlist = await self._client.users_playlists(kind, owner)

        if not isinstance(playlist, Playlist):
            raise YnisonError(f'Плейлист {playlist_id} не найден')

        return playlist

    async def _fetch_tracks(self, track_ids: Sequence[str]) -> List[Track]:
        tracks: List[Track] = []
        for batch in make_track_batches(track_ids):
            loaded = await self._client.tracks(batch)
            check_loaded_tracks(batch, loaded)
            tracks.extend(loaded)

        return tracks
