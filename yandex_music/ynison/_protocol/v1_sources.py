"""Источники треков первой версии протокола."""

from dataclasses import replace
from typing import Dict, Optional, Sequence

from yandex_music.ynison._protocol.oneof import get_present_field
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import Analytics, Source, SourceContext, SourceType

_ENTITY_TYPES = {
    SourceType.ALBUM: ynison_state.PlayerQueueEntityType.ALBUM,
    SourceType.PLAYLIST: ynison_state.PlayerQueueEntityType.PLAYLIST,
    SourceType.ARTIST: ynison_state.PlayerQueueEntityType.ARTIST,
    SourceType.WAVE: ynison_state.PlayerQueueEntityType.RADIO,
    SourceType.GENERATIVE: ynison_state.PlayerQueueEntityType.GENERATIVE,
    SourceType.FM_RADIO: ynison_state.PlayerQueueEntityType.FM_RADIO,
    SourceType.VIDEO_CLIPS: ynison_state.PlayerQueueEntityType.VIDEO_WAVE,
}
_SOURCE_TYPES = {entity_type: source_type for source_type, entity_type in _ENTITY_TYPES.items()}


class SourceTable:
    """Таблица источников очереди: ключ в треке указывает на запись таблицы."""

    def __init__(
        self, entries: Sequence[ynison_state.PlayerQueueQueueWaveQueueEntityOptionsTrackSourceWithKey]
    ) -> None:
        """Создаёт таблицу из записей очереди.

        Args:
            entries: Записи, пришедшие от сервера. Сохраняются без изменений.
        """
        self.entries = list(entries)
        self._sources: Dict[int, Source] = {entry.key: _decode_source(entry) for entry in entries}
        self._keys: Dict[Source, int] = {source: key for key, source in self._sources.items()}

    def get_source(self, key: int) -> Optional[Source]:
        """Возвращает источник по ключу.

        Args:
            key: Ключ из трека.

        Returns:
            :obj:`yandex_music.ynison.playback.Source` | :obj:`None`: Источник или :obj:`None`, если записи нет.
        """
        return self._sources.get(key)

    def get_key(self, source: Optional[Source]) -> int:
        """Возвращает ключ источника и добавляет запись, если её ещё нет.

        Args:
            source: Источник трека.

        Returns:
            :obj:`int`: Ключ записи. `0`, если источник неизвестен.
        """
        if source is None or source.type is SourceType.UNSPECIFIED:
            return 0

        source = _normalize(source)
        if source not in self._keys:
            key = max(self._sources, default=0) + 1
            self.entries.append(_encode_source(source, key))
            self._sources[key] = source
            self._keys[source] = key

        return self._keys[source]


def decode_queue_source(message: ynison_state.PlayerQueue) -> Optional[Source]:
    """Определяет сущность, из которой запущена очередь.

    Args:
        message: Очередь первой версии протокола.

    Returns:
        :obj:`yandex_music.ynison.playback.Source` | :obj:`None`: Источник или :obj:`None`, если он не указан.
    """
    source_type = _SOURCE_TYPES.get(message.entity_type)
    if source_type is None:
        return None

    is_wave = source_type is SourceType.WAVE

    return Source(
        type=source_type,
        id='' if is_wave else message.entity_id,
        seeds=(message.entity_id,) if is_wave and message.entity_id != '' else (),
        filter_id=message.filter_optional,
        context=SourceContext(int(message.entity_context)),
    )


def encode_entity_type(source: Optional[Source]) -> ynison_state.PlayerQueueEntityType:
    """Возвращает тип сущности для устаревших полей очереди.

    Args:
        source: Сущность, из которой запущена очередь.

    Returns:
        :obj:`yandex_music.ynison.models.ynison_state.PlayerQueueEntityType`: Тип сущности.
    """
    various = ynison_state.PlayerQueueEntityType.VARIOUS

    return _ENTITY_TYPES.get(source.type, various) if source is not None else various


def encode_entity_id(source: Optional[Source]) -> str:
    """Возвращает идентификатор сущности для устаревших полей очереди.

    Args:
        source: Сущность, из которой запущена очередь.

    Returns:
        :obj:`str`: Идентификатор или пустая строка.
    """
    if source is None:
        return ''

    if source.type is SourceType.WAVE:
        return source.seeds[0] if len(source.seeds) > 0 else ''

    return source.id


def _normalize(source: Source) -> Source:
    return replace(source, seeds=(), analytics=Analytics())


def _decode_source(entry: ynison_state.PlayerQueueQueueWaveQueueEntityOptionsTrackSourceWithKey) -> Source:
    kind = get_present_field(wave_source=entry.wave_source, phonoteka_source=entry.phonoteka_source)

    if kind == 'wave_source':
        offline = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsWaveSourceSourceType.OFFLINE

        return Source(
            type=SourceType.WAVE,
            is_offline=entry.wave_source.source_type == offline,
        )

    if kind == 'phonoteka_source':
        return _decode_phonoteka(entry.phonoteka_source)

    return Source()


def _decode_phonoteka(message: ynison_state.PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource) -> Source:
    kind = get_present_field(
        artist_id=message.artist_id,
        playlist_id=message.playlist_id,
        album_id=message.album_id,
        source_track=message.source_track,
    )
    context = SourceContext(int(message.entity_context))

    if kind == 'album_id':
        return Source(type=SourceType.ALBUM, id=message.album_id.id, context=context)
    if kind == 'artist_id':
        return Source(type=SourceType.ARTIST, id=message.artist_id.id, context=context)
    if kind == 'playlist_id':
        return Source(
            type=SourceType.PLAYLIST,
            id=message.playlist_id.id,
            filter_id=message.playlist_id.filter_optional,
            context=context,
        )
    if kind == 'source_track':
        return Source(
            type=SourceType.SIMILAR_TRACKS,
            id=message.source_track.id,
            title=message.source_track.title,
            context=context,
        )

    return Source(context=context)


def _encode_source(source: Source, key: int) -> ynison_state.PlayerQueueQueueWaveQueueEntityOptionsTrackSourceWithKey:
    entry = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsTrackSourceWithKey(key=key)

    if source.type is SourceType.WAVE:
        source_types = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsWaveSourceSourceType
        entry.wave_source = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsWaveSource(
            source_type=source_types.OFFLINE if source.is_offline else source_types.ONLINE_BY_DEFAULT,
        )
    else:
        entry.phonoteka_source = _encode_phonoteka(source)

    return entry


def _encode_phonoteka(source: Source) -> ynison_state.PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource:
    message = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsPhonotekaSource(
        entity_context=ynison_state.PlayerQueueEntityContext(int(source.context))
    )

    if source.type is SourceType.ALBUM:
        message.album_id = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsAlbumId(id=source.id)
    elif source.type is SourceType.ARTIST:
        message.artist_id = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsArtistId(id=source.id)
    elif source.type is SourceType.PLAYLIST:
        message.playlist_id = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsPlaylistId(
            id=source.id, filter_optional=source.filter_id
        )
    elif source.type is SourceType.SIMILAR_TRACKS:
        message.source_track = ynison_state.PlayerQueueQueueWaveQueueEntityOptionsSourceTrack(
            id=source.id, title=source.title
        )

    return message
