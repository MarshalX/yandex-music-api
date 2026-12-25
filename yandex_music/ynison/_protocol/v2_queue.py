"""Очередь и настройки воспроизведения второй версии протокола."""

import logging
from dataclasses import replace
from typing import List, Optional, Tuple

from yandex_music.ynison._core.queue import has_recommendation, normalize
from yandex_music.ynison._protocol.player_options import PlayerOptions
from yandex_music.ynison._protocol.v2_sources import (
    ClipSourceTable,
    TrackSourceTable,
    decode_analytics,
    decode_item_source,
    encode_analytics,
)
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import (
    Analytics,
    ItemType,
    PlaybackState,
    Queue,
    QueueItem,
    QueueType,
    RepeatMode,
    Source,
    StateVersion,
    WaveSession,
)

logger = logging.getLogger('yandex_music.ynison')

_REPEAT_MODES = {
    RepeatMode.NONE: v2.RepeatMode.REPEAT_MODE_NONE_BY_DEFAULT,
    RepeatMode.ONE: v2.RepeatMode.REPEAT_MODE_ONE,
    RepeatMode.ALL: v2.RepeatMode.REPEAT_MODE_ALL,
}
_REPEAT_VALUES = {value: mode for mode, value in _REPEAT_MODES.items()}


def decode_repeat_mode(message: v2.RepeatMode) -> RepeatMode:
    """Разбирает режим повтора.

    Args:
        message: Режим второй версии протокола.

    Returns:
        :obj:`yandex_music.ynison.playback.RepeatMode`: Режим. Неизвестный считается выключенным.
    """
    return _REPEAT_VALUES.get(message, RepeatMode.NONE)


def encode_repeat_mode(repeat_mode: RepeatMode) -> v2.RepeatMode:
    """Собирает режим повтора.

    Args:
        repeat_mode: Режим.

    Returns:
        :obj:`yandex_music.ynison.models.v2.RepeatMode`: Режим второй версии протокола.
    """
    return _REPEAT_MODES[repeat_mode]


def decode_options(message: v2.PlayerOptions, version: StateVersion) -> PlayerOptions:
    """Разбирает повтор и перемешивание.

    Args:
        message: Настройки второй версии протокола.
        version: Версия изменения.

    Returns:
        :obj:`yandex_music.ynison._protocol.player_options.PlayerOptions`: Настройки.
    """
    indices = tuple(message.shuffle.playable_indices) if message.shuffle is not None else ()
    if message.repeat_mode is v2.RepeatMode.UNRECOGNIZED:
        logger.warning(
            'Ynison v2: неизвестный режим повтора считается выключенным: %s', message.to_dict()['repeat_mode']
        )

    return PlayerOptions(
        repeat_mode=decode_repeat_mode(message.repeat_mode),
        shuffle=indices if len(indices) > 0 else None,
        version=version,
    )


def encode_options(state: PlaybackState) -> v2.PlayerOptions:
    """Собирает повтор и перемешивание, сохраняя неизвестные поля исходного сообщения.

    Args:
        state: Состояние.

    Returns:
        :obj:`yandex_music.ynison.models.v2.PlayerOptions`: Настройки второй версии протокола.
    """
    queue = state.queue
    raw = state.raw.options if isinstance(state.raw, v2.PlayerState) else None
    base = raw if raw is not None else v2.PlayerOptions()

    if queue.type is QueueType.UNKNOWN:
        return base

    is_same_repeat = decode_repeat_mode(base.repeat_mode) is queue.repeat_mode

    return base.evolve(
        repeat_mode=base.repeat_mode if is_same_repeat else encode_repeat_mode(queue.repeat_mode),
        shuffle=_encode_shuffle(queue),
    )


def _encode_shuffle(queue: Queue) -> Optional[v2.Shuffle]:
    has_list = queue.type in (QueueType.TRACKS, QueueType.VIDEO_CLIPS)
    if queue.shuffle is None or not has_list:
        return None

    return v2.Shuffle(playable_indices=list(queue.shuffle))


def decode_queue(message: v2.PlayerState, version: StateVersion) -> Queue:
    """Разбирает очередь вместе с повтором и перемешиванием.

    Вторая версия протокола передаёт название и обложку только текущего элемента.

    Args:
        message: Состояние плеера второй версии протокола.
        version: Версия состояния.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь.
    """
    raw = message.queue if message.queue is not None else v2.PlayerQueue()
    options = decode_options(message.options if message.options is not None else v2.PlayerOptions(), version)
    queue = normalize(
        replace(
            _decode_typed_queue(raw),
            repeat_mode=options.repeat_mode,
            shuffle=options.shuffle,
            analytics=decode_analytics(raw.analytics_context),
            version=version,
            raw=raw,
        )
    )

    return _add_fallback_meta(queue, message.fallback_meta)


def encode_queue(queue: Queue) -> v2.PlayerQueue:
    """Собирает очередь, сохраняя неизвестные поля исходного сообщения.

    Локальных треков во второй версии протокола нет, такая очередь отправляется пустой.
    Очередь неизвестного типа возвращается без изменений.

    Args:
        queue: Очередь.

    Returns:
        :obj:`yandex_music.ynison.models.v2.PlayerQueue`: Очередь второй версии протокола.
    """
    base = queue.raw if isinstance(queue.raw, v2.PlayerQueue) else v2.PlayerQueue()
    if queue.type is QueueType.UNKNOWN:
        return base

    analytics = encode_analytics(queue.analytics, base.analytics_context)
    item = queue.items[0] if len(queue.items) > 0 else None

    if item is None and has_recommendation(queue):
        return _set_queue(base, analytics, wave_queue=_encode_tracks(queue, base.wave_queue))

    if item is None or queue.type in (QueueType.EMPTY, QueueType.LOCAL_TRACKS):
        empty_queue = base.empty_queue if base.empty_queue is not None else v2.EmptyQueue()

        return _set_queue(base, analytics, empty_queue=empty_queue)

    if queue.type in (QueueType.GENERATIVE, QueueType.FM_RADIO):
        return _encode_stream(queue, item, base, analytics)

    if queue.type is QueueType.VIDEO_CLIPS:
        return _set_queue(base, analytics, video_wave_queue=_encode_clips(queue, base.video_wave_queue))

    return _set_queue(base, analytics, wave_queue=_encode_tracks(queue, base.wave_queue))


def encode_fallback_meta(state: PlaybackState) -> v2.FallbackPlayableMeta:
    """Собирает название и обложку текущего элемента.

    Название и обложка неизвестны, если элемент пришёл с другого устройства и ещё не играл.

    Args:
        state: Состояние.

    Returns:
        :obj:`yandex_music.ynison.models.v2.FallbackPlayableMeta`: Метаданные для пультов.
    """
    raw = state.raw.fallback_meta if isinstance(state.raw, v2.PlayerState) else None
    item = state.current_item
    title = item.title if item is not None else ''
    cover_url = item.cover_url if item is not None else None

    if raw is not None and (state.queue.type is QueueType.UNKNOWN or (raw.title, raw.cover_url) == (title, cover_url)):
        return raw

    return v2.FallbackPlayableMeta(title=title, cover_url=cover_url)


def _encode_stream(
    queue: Queue, item: QueueItem, base: v2.PlayerQueue, analytics: v2.AnalyticsContext
) -> v2.PlayerQueue:
    if queue.type is QueueType.GENERATIVE:
        generative = base.generative_queue if base.generative_queue is not None else v2.GenerativeQueue()
        generative = generative.evolve(id=queue.id, playable=_encode_infinite(item))

        return _set_queue(base, analytics, generative_queue=generative)

    fm_radio = base.fm_radio_queue if base.fm_radio_queue is not None else v2.FmRadioQueue()
    fm_radio = fm_radio.evolve(id=queue.id, playable=_encode_infinite(item))

    return _set_queue(base, analytics, fm_radio_queue=fm_radio)


def _set_queue(
    base: v2.PlayerQueue,
    analytics: v2.AnalyticsContext,
    empty_queue: Optional[v2.EmptyQueue] = None,
    wave_queue: Optional[v2.WaveQueue] = None,
    generative_queue: Optional[v2.GenerativeQueue] = None,
    fm_radio_queue: Optional[v2.FmRadioQueue] = None,
    video_wave_queue: Optional[v2.VideoWaveQueue] = None,
) -> v2.PlayerQueue:
    branches = (
        (base.empty_queue, empty_queue),
        (base.wave_queue, wave_queue),
        (base.generative_queue, generative_queue),
        (base.fm_radio_queue, fm_radio_queue),
        (base.video_wave_queue, video_wave_queue),
    )
    is_same_branch = any(old is not None and new is not None for old, new in branches)
    base = base if is_same_branch else v2.PlayerQueue()

    return base.evolve(
        empty_queue=empty_queue,
        wave_queue=wave_queue,
        generative_queue=generative_queue,
        fm_radio_queue=fm_radio_queue,
        video_wave_queue=video_wave_queue,
        analytics_context=analytics,
    )


def _decode_typed_queue(message: v2.PlayerQueue) -> Queue:
    if message.wave_queue is not None:
        return _decode_tracks(message.wave_queue)

    if message.generative_queue is not None:
        generative = message.generative_queue

        return Queue(
            type=QueueType.GENERATIVE,
            items=_decode_infinite(generative.playable),
            current_index=0,
            id=generative.id,
            source=Source.generative(generative.id),
        )

    if message.fm_radio_queue is not None:
        fm_radio = message.fm_radio_queue

        return Queue(
            type=QueueType.FM_RADIO,
            items=_decode_infinite(fm_radio.playable),
            current_index=0,
            id=fm_radio.id,
            source=Source.fm_radio(fm_radio.id),
        )

    if message.video_wave_queue is not None:
        clips = message.video_wave_queue
        table = ClipSourceTable(clips.video_clip_sources)

        return Queue(
            type=QueueType.VIDEO_CLIPS,
            items=tuple(_decode_clip(playable, table) for playable in clips.playable_list),
            current_index=clips.current_playable_index,
            id=clips.id,
            source=Source.video_clips(clips.id),
        )

    is_unknown = message.empty_queue is None and message.has_unknown_fields()

    return Queue(type=QueueType.UNKNOWN if is_unknown else QueueType.EMPTY)


def _decode_tracks(message: v2.WaveQueue) -> Queue:
    table = TrackSourceTable(message.track_sources)
    items = tuple(_decode_track(playable, table) for playable in message.playable_list)
    wave = _decode_wave(message.wave_entity, table)

    return Queue(
        type=QueueType.TRACKS if len(items) > 0 else QueueType.EMPTY,
        items=items,
        current_index=message.current_playable_index,
        live_index=message.live_playable_index,
        source=Source.wave(wave.seeds) if wave is not None else _get_common_source(items),
        wave=wave,
    )


def _decode_wave(message: Optional[v2.WaveSession], table: TrackSourceTable) -> Optional[WaveSession]:
    if message is None:
        return None

    recommended = message.next_recommended_playable

    return WaveSession(
        session_id=message.session_id,
        seeds=tuple(message.seeds),
        recommended=(_decode_track(recommended, table),) if recommended is not None else (),
    )


def _get_common_source(items: Tuple[QueueItem, ...]) -> Optional[Source]:
    sources = {item.source for item in items}

    return next(iter(sources)) if len(sources) == 1 else None


def _decode_track(message: v2.TrackPlayable, table: TrackSourceTable) -> QueueItem:
    source = table.get_source(message.track_source_key)

    return QueueItem(
        id=message.track.id if message.track is not None else '',
        album_id=message.track.album_id if message.track is not None else None,
        batch_id=message.batch_id,
        source=decode_item_source(source),
        analytics=source.analytics,
        raw=message,
    )


def _decode_infinite(message: Optional[v2.InfinitePlayable]) -> Tuple[QueueItem, ...]:
    if message is None:
        return ()

    item = QueueItem(
        id=message.id,
        type=ItemType.INFINITE,
        analytics=decode_analytics(message.analytics_context),
        raw=message,
    )

    return (item,)


def _decode_clip(message: v2.VideoClipPlayable, table: ClipSourceTable) -> QueueItem:
    return QueueItem(
        id=message.clip_id,
        type=ItemType.VIDEO_CLIP,
        analytics=table.get_analytics(message.video_clip_source_key),
        raw=message,
    )


def _add_fallback_meta(queue: Queue, meta: Optional[v2.FallbackPlayableMeta]) -> Queue:
    current = queue.current_item
    if current is None or meta is None:
        return queue

    item = replace(current, title=meta.title, cover_url=meta.cover_url)
    items = (*queue.items[: queue.current_index], item, *queue.items[queue.current_index + 1 :])

    return replace(queue, items=items)


def _encode_tracks(queue: Queue, raw: Optional[v2.WaveQueue]) -> v2.WaveQueue:
    base = raw if raw is not None else v2.WaveQueue()
    table = TrackSourceTable(base.track_sources)
    playables = [_encode_track(item, table) for item in queue.items]
    recommended = _encode_recommended(queue.wave, table)
    linked = [*playables, recommended] if recommended is not None else playables

    return base.evolve(
        current_playable_index=max(queue.current_index, 0),
        live_playable_index=max(queue.live_index, 0) if queue.wave is not None else len(playables),
        playable_list=playables,
        wave_entity=_encode_wave(queue.wave, base.wave_entity, recommended),
        track_sources=table.get_entries({playable.track_source_key for playable in linked}),
    )


def _encode_recommended(wave: Optional[WaveSession], table: TrackSourceTable) -> Optional[v2.TrackPlayable]:
    if wave is None or len(wave.recommended) == 0 or wave.recommended[0].batch_id is None:
        return None

    return _encode_track(wave.recommended[0], table)


def _encode_wave(
    wave: Optional[WaveSession], raw: Optional[v2.WaveSession], recommended: Optional[v2.TrackPlayable]
) -> Optional[v2.WaveSession]:
    if wave is None:
        return None

    base = raw if raw is not None and raw.session_id == wave.session_id else v2.WaveSession()

    return base.evolve(
        session_id=wave.session_id,
        seeds=list(wave.seeds),
        next_recommended_playable=recommended,
    )


def _encode_track(item: QueueItem, table: TrackSourceTable) -> v2.TrackPlayable:
    raw = item.raw if isinstance(item.raw, v2.TrackPlayable) else None

    if raw is not None and table.has_key(raw.track_source_key) and _is_same_track(_decode_track(raw, table), item):
        return raw

    base = raw if raw is not None else v2.TrackPlayable()
    track = base.track if base.track is not None else v2.Track()
    source = item.source if item.source is not None else Source()
    analytics = item.analytics if item.analytics != Analytics() else source.analytics

    return base.evolve(
        track=track.evolve(id=item.id, album_id=item.album_id),
        batch_id=item.batch_id,
        track_source_key=table.get_key(replace(source, analytics=analytics)),
    )


def _is_same_track(known: QueueItem, item: QueueItem) -> bool:
    return (known.id, known.album_id, known.batch_id, known.source, known.analytics) == (
        item.id,
        item.album_id,
        item.batch_id,
        item.source,
        item.analytics,
    )


def _encode_infinite(item: QueueItem) -> v2.InfinitePlayable:
    base = item.raw if isinstance(item.raw, v2.InfinitePlayable) else v2.InfinitePlayable()

    return base.evolve(id=item.id, analytics_context=encode_analytics(item.analytics, base.analytics_context))


def _encode_clips(queue: Queue, raw: Optional[v2.VideoWaveQueue]) -> v2.VideoWaveQueue:
    base = raw if raw is not None else v2.VideoWaveQueue()
    table = ClipSourceTable(base.video_clip_sources)
    playables: List[v2.VideoClipPlayable] = [_encode_clip(item, table) for item in queue.items]

    return base.evolve(
        id=queue.id,
        current_playable_index=max(queue.current_index, 0),
        playable_list=playables,
        video_clip_sources=table.get_entries({playable.video_clip_source_key for playable in playables}),
    )


def _encode_clip(item: QueueItem, table: ClipSourceTable) -> v2.VideoClipPlayable:
    raw = item.raw if isinstance(item.raw, v2.VideoClipPlayable) else None

    if raw is not None and table.has_key(raw.video_clip_source_key):
        known = _decode_clip(raw, table)
        if (known.id, known.analytics) == (item.id, item.analytics):
            return raw

    base = raw if raw is not None else v2.VideoClipPlayable()

    return base.evolve(clip_id=item.id, video_clip_source_key=table.get_key(item.analytics))
