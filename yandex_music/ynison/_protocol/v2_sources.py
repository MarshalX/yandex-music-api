"""Источники треков и клипов второй версии протокола."""

from dataclasses import replace
from typing import Dict, List, Optional, Sequence, Set

from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import Analytics, Source, SourceContext, SourceType


def decode_analytics(message: Optional[v2.AnalyticsContext]) -> Analytics:
    """Разбирает метки для отчётов.

    Args:
        message: Аналитический контекст второй версии протокола.

    Returns:
        :obj:`yandex_music.ynison.playback.Analytics`: Метки.
    """
    if message is None:
        return Analytics()

    return Analytics(
        from_=message.from_,
        navigation_id=message.navigation_id,
        playback_action_id=message.playback_action_id,
    )


def encode_analytics(analytics: Analytics, base: Optional[v2.AnalyticsContext] = None) -> v2.AnalyticsContext:
    """Собирает метки для отчётов.

    Args:
        analytics: Метки.
        base: Исходное сообщение, неизвестные поля которого нужно сохранить.

    Returns:
        :obj:`yandex_music.ynison.models.v2.AnalyticsContext`: Аналитический контекст второй версии протокола.
    """
    message = base if base is not None else v2.AnalyticsContext()

    return message.evolve(
        from_=analytics.from_,
        navigation_id=analytics.navigation_id,
        playback_action_id=analytics.playback_action_id,
    )


def decode_source(message: Optional[v2.TrackSource]) -> Source:
    """Разбирает источник трека.

    Args:
        message: Источник второй версии протокола.

    Returns:
        :obj:`yandex_music.ynison.playback.Source`: Источник. Неизвестный имеет тип `UNSPECIFIED`.
    """
    if message is None:
        return Source()

    source = Source()

    if message.wave_source is not None:
        source = Source(
            type=SourceType.WAVE,
            seeds=tuple(message.wave_source.seeds),
            is_offline=message.wave_source.source_type is v2.SourceType.OFFLINE,
        )
    elif message.phonoteka_source is not None:
        source = _decode_phonoteka(message.phonoteka_source)

    return replace(source, analytics=decode_analytics(message.analytics_context), raw=message)


def decode_item_source(source: Source) -> Optional[Source]:
    """Отделяет источник элемента очереди от меток для отчётов.

    Args:
        source: Источник, полученный из :func:`decode_source`.

    Returns:
        :obj:`yandex_music.ynison.playback.Source` | :obj:`None`: Источник без меток или :obj:`None`,
            если сервер его не передал.
    """
    is_empty = source.type is SourceType.UNSPECIFIED and source.context is SourceContext.DEFAULT
    if is_empty and not _is_unknown(_get_raw(source)):
        return None

    return replace(source, analytics=Analytics())


def encode_source(source: Source) -> v2.TrackSource:
    """Собирает источник трека, сохраняя неизвестные поля исходного сообщения.

    Args:
        source: Источник.

    Returns:
        :obj:`yandex_music.ynison.models.v2.TrackSource`: Источник второй версии протокола.
    """
    raw = _get_raw(source)

    if raw is not None:
        is_same = decode_analytics(raw.analytics_context) == source.analytics

        return (
            raw if is_same else raw.evolve(analytics_context=encode_analytics(source.analytics, raw.analytics_context))
        )

    analytics = encode_analytics(source.analytics)

    if source.type is SourceType.WAVE:
        source_type = v2.SourceType.OFFLINE if source.is_offline else v2.SourceType.ONLINE_BY_DEFAULT
        wave_source = v2.WaveSource(source_type=source_type, seeds=list(source.seeds))

        return v2.TrackSource(wave_source=wave_source, analytics_context=analytics)

    return v2.TrackSource(phonoteka_source=encode_phonoteka(source), analytics_context=analytics)


def encode_phonoteka(source: Source) -> v2.PhonotekaSource:
    """Собирает фонотечный источник, сохраняя неизвестные поля исходного сообщения.

    Args:
        source: Источник.

    Returns:
        :obj:`yandex_music.ynison.models.v2.PhonotekaSource`: Источник второй версии протокола.
    """
    raw = _get_raw(source)
    if raw is not None and raw.phonoteka_source is not None:
        return raw.phonoteka_source

    message = v2.PhonotekaSource(entity_context=v2.EntityContext(source.context.value))

    if source.type is SourceType.ALBUM:
        message.album = v2.Album(id=source.id)
    elif source.type is SourceType.ARTIST:
        message.artist = v2.Artist(id=source.id)
    elif source.type is SourceType.PLAYLIST:
        message.playlist = v2.Playlist(id=source.id, filter=source.filter_id)
    elif source.type is SourceType.SIMILAR_TRACKS:
        message.source_track = v2.SourceTrack(id=source.id, title=source.title)

    return message


class TrackSourceTable:
    """Таблица источников очереди: ключ в треке указывает на запись таблицы."""

    def __init__(self, entries: Sequence[v2.TrackSourceWithKey]) -> None:
        """Создаёт таблицу из записей очереди.

        Args:
            entries: Записи, пришедшие от сервера. Сохраняются без изменений.
        """
        self._entries: Dict[int, v2.TrackSourceWithKey] = {entry.key: entry for entry in entries}
        self._sources: Dict[int, Source] = {entry.key: decode_source(entry.track_source) for entry in entries}
        self._keys: Dict[Source, int] = {
            source: key for key, source in self._sources.items() if not _is_unknown(self._entries[key].track_source)
        }

    def has_key(self, key: int) -> bool:
        """Проверяет, есть ли запись с таким ключом.

        Args:
            key: Ключ.

        Returns:
            :obj:`bool`: Есть ли запись.
        """
        return key in self._entries

    def get_source(self, key: int) -> Source:
        """Возвращает источник по ключу.

        Args:
            key: Ключ из трека.

        Returns:
            :obj:`yandex_music.ynison.playback.Source`: Источник. Если записи нет, имеет тип `UNSPECIFIED`.
        """
        return self._sources.get(key, Source())

    def get_key(self, source: Source) -> int:
        """Возвращает ключ источника и добавляет запись, если её ещё нет.

        Неизвестный библиотеке источник не смешивается с похожим на него известным.

        Args:
            source: Источник трека вместе с метками для отчётов.

        Returns:
            :obj:`int`: Ключ записи.
        """
        is_unknown = _is_unknown(_get_raw(source))
        known_key = self._find_key(encode_source(source)) if is_unknown else self._keys.get(source)
        if known_key is not None:
            return known_key

        key = max(self._entries, default=0) + 1
        self._entries[key] = v2.TrackSourceWithKey(key=key, track_source=encode_source(source))
        self._sources[key] = source
        if not is_unknown:
            self._keys[source] = key

        return key

    def get_entries(self, used_keys: Set[int]) -> List[v2.TrackSourceWithKey]:
        """Возвращает записи, на которые ссылаются треки.

        Args:
            used_keys: Ключи из треков.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison.models.v2.TrackSourceWithKey`: Записи таблицы.
        """
        return [entry for key, entry in self._entries.items() if key in used_keys]

    def _find_key(self, message: v2.TrackSource) -> Optional[int]:
        return next((key for key, entry in self._entries.items() if entry.track_source == message), None)


class ClipSourceTable:
    """Таблица источников видеоклипов. Источник клипа несёт только метки для отчётов."""

    def __init__(self, entries: Sequence[v2.VideoClipSourceWithKey]) -> None:
        """Создаёт таблицу из записей очереди.

        Args:
            entries: Записи, пришедшие от сервера. Сохраняются без изменений.
        """
        self._entries: Dict[int, v2.VideoClipSourceWithKey] = {entry.key: entry for entry in entries}
        self._analytics: Dict[int, Analytics] = {entry.key: _decode_clip_analytics(entry) for entry in entries}
        self._keys: Dict[Analytics, int] = {analytics: key for key, analytics in self._analytics.items()}

    def has_key(self, key: int) -> bool:
        """Проверяет, есть ли запись с таким ключом.

        Args:
            key: Ключ.

        Returns:
            :obj:`bool`: Есть ли запись.
        """
        return key in self._entries

    def get_analytics(self, key: int) -> Analytics:
        """Возвращает метки по ключу.

        Args:
            key: Ключ из клипа.

        Returns:
            :obj:`yandex_music.ynison.playback.Analytics`: Метки. Пустые, если записи нет.
        """
        return self._analytics.get(key, Analytics())

    def get_key(self, analytics: Analytics) -> int:
        """Возвращает ключ меток и добавляет запись, если её ещё нет.

        Args:
            analytics: Метки клипа.

        Returns:
            :obj:`int`: Ключ записи.
        """
        if analytics not in self._keys:
            key = max(self._entries, default=0) + 1
            source = v2.VideoClipSource(analytics_context=encode_analytics(analytics))
            self._entries[key] = v2.VideoClipSourceWithKey(key=key, video_clip_source=source)
            self._analytics[key] = analytics
            self._keys[analytics] = key

        return self._keys[analytics]

    def get_entries(self, used_keys: Set[int]) -> List[v2.VideoClipSourceWithKey]:
        """Возвращает записи, на которые ссылаются клипы.

        Args:
            used_keys: Ключи из клипов.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison.models.v2.VideoClipSourceWithKey`: Записи таблицы.
        """
        return [entry for key, entry in self._entries.items() if key in used_keys]


def _decode_clip_analytics(entry: v2.VideoClipSourceWithKey) -> Analytics:
    source = entry.video_clip_source

    return decode_analytics(source.analytics_context if source is not None else None)


def _decode_phonoteka(message: v2.PhonotekaSource) -> Source:
    is_known = message.entity_context is not v2.EntityContext.UNRECOGNIZED
    context = SourceContext(message.entity_context.value) if is_known else SourceContext.DEFAULT

    if message.album is not None:
        return Source(type=SourceType.ALBUM, id=message.album.id, context=context)
    if message.artist is not None:
        return Source(type=SourceType.ARTIST, id=message.artist.id, context=context)
    if message.playlist is not None:
        return Source(
            type=SourceType.PLAYLIST,
            id=message.playlist.id,
            filter_id=message.playlist.filter,
            context=context,
        )
    if message.source_track is not None:
        return Source(
            type=SourceType.SIMILAR_TRACKS,
            id=message.source_track.id,
            title=message.source_track.title,
            context=context,
        )

    return Source(context=context)


def _get_raw(source: Source) -> Optional[v2.TrackSource]:
    raw = source.raw
    if not isinstance(raw, v2.TrackSource):
        return None

    is_same = replace(decode_source(raw), analytics=source.analytics) == source

    return raw if is_same else None


def _is_unknown(message: Optional[v2.TrackSource]) -> bool:
    if message is None:
        return False
    if message.wave_source is not None:
        return message.wave_source.source_type is v2.SourceType.UNRECOGNIZED

    phonoteka = message.phonoteka_source
    if phonoteka is None:
        return message.has_unknown_fields()

    entities = (phonoteka.album, phonoteka.artist, phonoteka.playlist, phonoteka.source_track)
    has_entity = any(entity is not None for entity in entities)

    return phonoteka.entity_context is v2.EntityContext.UNRECOGNIZED or (
        not has_entity and phonoteka.has_unknown_fields()
    )
