"""Очередь первой версии протокола."""

from dataclasses import replace
from typing import Dict, List, Optional

from yandex_music.ynison._core.queue import is_valid_order, normalize
from yandex_music.ynison._protocol.oneof import get_present_field
from yandex_music.ynison._protocol.v1_sources import (
    SourceTable,
    decode_queue_source,
    encode_entity_id,
    encode_entity_type,
)
from yandex_music.ynison.models import ynison_state
from yandex_music.ynison.playback import (
    Analytics,
    ItemType,
    Queue,
    QueueItem,
    QueueType,
    RepeatMode,
    StateVersion,
    WaveSession,
)

_ITEM_TYPES = {
    ItemType.UNSPECIFIED: ynison_state.PlayablePlayableType.UNSPECIFIED,
    ItemType.TRACK: ynison_state.PlayablePlayableType.TRACK,
    ItemType.LOCAL_TRACK: ynison_state.PlayablePlayableType.LOCAL_TRACK,
    ItemType.INFINITE: ynison_state.PlayablePlayableType.INFINITE,
    ItemType.VIDEO_CLIP: ynison_state.PlayablePlayableType.VIDEO_CLIP,
}
_PLAYABLE_TYPES = {playable_type: item_type for item_type, playable_type in _ITEM_TYPES.items()}
_REPEAT_MODES = {
    RepeatMode.NONE: ynison_state.PlayerStateOptionsRepeatMode.NONE,
    RepeatMode.ONE: ynison_state.PlayerStateOptionsRepeatMode.ONE,
    RepeatMode.ALL: ynison_state.PlayerStateOptionsRepeatMode.ALL,
}
_REPEAT_VALUES = {value: mode for mode, value in _REPEAT_MODES.items()}
_QUEUE_KINDS = {
    'wave_queue': QueueType.TRACKS,
    'generative_queue': QueueType.GENERATIVE,
    'fm_radio_queue': QueueType.FM_RADIO,
    'video_wave_queue': QueueType.VIDEO_CLIPS,
    'local_tracks_queue': QueueType.LOCAL_TRACKS,
}
_LEGACY_QUEUE_TYPES = {
    ynison_state.PlayerQueueEntityType.GENERATIVE: QueueType.GENERATIVE,
    ynison_state.PlayerQueueEntityType.FM_RADIO: QueueType.FM_RADIO,
    ynison_state.PlayerQueueEntityType.VIDEO_WAVE: QueueType.VIDEO_CLIPS,
    ynison_state.PlayerQueueEntityType.LOCAL_TRACKS: QueueType.LOCAL_TRACKS,
}


def decode_version(message: ynison_state.UpdateVersion) -> StateVersion:
    """Разбирает версию изменения.

    Args:
        message: Версия первой версии протокола. Нулевой номер означает, что версии нет.

    Returns:
        :obj:`yandex_music.ynison.playback.StateVersion`: Версия.
    """
    return StateVersion(
        id=str(message.version) if message.version != 0 else '',
        device_id=message.device_id,
        timestamp_ms=message.timestamp_ms,
    )


def encode_version(version: StateVersion) -> ynison_state.UpdateVersion:
    """Собирает версию изменения.

    Args:
        version: Версия.

    Returns:
        :obj:`yandex_music.ynison.models.ynison_state.UpdateVersion`: Версия первой версии протокола.
    """
    return ynison_state.UpdateVersion(
        device_id=version.device_id,
        version=int(version.id) if version.id != '' else 0,
        timestamp_ms=version.timestamp_ms,
    )


def decode_queue(message: ynison_state.PlayerQueue) -> Queue:
    """Разбирает очередь.

    Первая версия протокола повторяет следующую рекомендацию волны в конце списка треков.
    В публичной модели этого повтора нет.

    Args:
        message: Очередь первой версии протокола.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь.
    """
    kind = _get_queue_kind(message.queue)
    wave_queue = message.queue.wave_queue
    sources = SourceTable(wave_queue.entity_options.track_sources)
    items = tuple(_decode_item(playable, sources) for playable in message.playable_list)
    indices = tuple(message.shuffle_optional.playable_indices)

    queue = Queue(
        type=_decode_type(message, kind),
        items=items,
        current_index=message.current_playable_index,
        live_index=wave_queue.live_playable_index,
        repeat_mode=_REPEAT_VALUES.get(message.options.repeat_mode, RepeatMode.NONE),
        shuffle=indices if len(indices) > 0 else None,
        id=_decode_id(message, kind),
        source=decode_queue_source(message),
        wave=_decode_wave(message, sources),
        analytics=Analytics(
            from_=message.from_optional if message.from_optional is not None else '',
            navigation_id=message.navigation_id_optional,
            playback_action_id=message.playback_action_id_optional,
        ),
        version=decode_version(message.version),
        raw=message,
    )

    return normalize(_drop_preview(queue))


def encode_queue(queue: Queue) -> ynison_state.PlayerQueue:
    """Собирает очередь, сохраняя неизвестные поля исходного сообщения.

    Args:
        queue: Очередь.

    Returns:
        :obj:`yandex_music.ynison.models.ynison_state.PlayerQueue`: Очередь первой версии протокола.
    """
    raw = queue.raw
    is_continued = isinstance(raw, ynison_state.PlayerQueue) and len(raw.playable_list) > 0
    base = raw if is_continued and isinstance(raw, ynison_state.PlayerQueue) else _create_queue(queue)

    kind = _get_queue_kind(base.queue)
    sources = SourceTable(base.queue.wave_queue.entity_options.track_sources)
    recommended = queue.wave.recommended if queue.wave is not None else ()
    playables = [_encode_item(item, sources) for item in (*queue.items, *recommended[:1])]
    recommended_playables = [_encode_item(item, sources) for item in recommended]
    preview_indices = range(len(queue.items), len(playables))
    shuffle = (
        ynison_state.Shuffle(playable_indices=[*queue.shuffle, *preview_indices])
        if queue.shuffle is not None
        else ynison_state.Shuffle()
    )

    changes: Dict[str, object] = {
        'current_playable_index': queue.current_index,
        'playable_list': playables,
        'shuffle_optional': shuffle,
        'version': encode_version(queue.version),
    }

    if _REPEAT_VALUES.get(base.options.repeat_mode, RepeatMode.NONE) is not queue.repeat_mode:
        changes['options'] = base.options.evolve(repeat_mode=_REPEAT_MODES[queue.repeat_mode])
    if kind == 'wave_queue':
        wave_queue = _encode_wave(base.queue.wave_queue, queue, sources, recommended_playables)
        changes['queue'] = base.queue.evolve(wave_queue=wave_queue)

    return base.evolve(**changes)


def _get_queue_kind(queue: ynison_state.PlayerQueueQueue) -> str:
    return get_present_field(
        wave_queue=queue.wave_queue,
        generative_queue=queue.generative_queue,
        fm_radio_queue=queue.fm_radio_queue,
        video_wave_queue=queue.video_wave_queue,
        local_tracks_queue=queue.local_tracks_queue,
    )


def _decode_type(message: ynison_state.PlayerQueue, kind: str) -> QueueType:
    queue_type = _QUEUE_KINDS.get(kind, _LEGACY_QUEUE_TYPES.get(message.entity_type, QueueType.TRACKS))

    if queue_type is QueueType.TRACKS and len(message.playable_list) == 0:
        return QueueType.EMPTY

    return queue_type


def _decode_id(message: ynison_state.PlayerQueue, kind: str) -> str:
    if kind == 'generative_queue':
        return message.queue.generative_queue.id
    if kind == 'fm_radio_queue':
        return message.queue.fm_radio_queue.id
    if kind == 'video_wave_queue':
        return message.queue.video_wave_queue.id

    return message.entity_id if message.entity_type in _LEGACY_QUEUE_TYPES else ''


def _decode_wave(message: ynison_state.PlayerQueue, sources: SourceTable) -> Optional[WaveSession]:
    wave_queue = message.queue.wave_queue
    session = wave_queue.entity_options.wave_entity_optional
    session_id = session.session_id if session.session_id != '' else _get_radio_session_id(message)

    if session_id == '':
        return None

    return WaveSession(
        session_id=session_id,
        seeds=tuple(session.seeds),
        recommended=tuple(_decode_item(playable, sources) for playable in wave_queue.recommended_playable_list),
    )


def _get_radio_session_id(message: ynison_state.PlayerQueue) -> str:
    return message.adding_options_optional.radio_options.session_id


def _drop_preview(queue: Queue) -> Queue:
    if queue.wave is None or len(queue.wave.recommended) == 0 or len(queue.items) == 0:
        return queue

    last_index = len(queue.items) - 1
    is_preview = (
        queue.items[-1].id == queue.wave.recommended[0].id
        and queue.current_index < last_index
        and queue.live_index < last_index
    )
    if not is_preview:
        return queue

    shuffle = queue.shuffle
    if shuffle is not None and is_valid_order(shuffle, len(queue.items)):
        shuffle = tuple(index for index in shuffle if index != last_index)

    return replace(queue, items=queue.items[:-1], shuffle=shuffle)


def _decode_item(playable: ynison_state.Playable, sources: SourceTable) -> QueueItem:
    kind = get_present_field(video_clip_info=playable.video_clip_info, track_info=playable.track_info)
    is_track = kind == 'track_info'

    return QueueItem(
        id=playable.playable_id,
        album_id=playable.album_id_optional,
        type=_PLAYABLE_TYPES.get(playable.playable_type, ItemType.UNSPECIFIED),
        title=playable.title,
        cover_url=playable.cover_url_optional,
        batch_id=playable.track_info.batch_id_optional if is_track else None,
        source=sources.get_source(playable.track_info.track_source_key) if is_track else None,
        analytics=Analytics(
            from_=playable.from_,
            navigation_id=playable.navigation_id_optional,
            playback_action_id=playable.playback_action_id_optional,
        ),
        raw=playable,
    )


def _encode_item(item: QueueItem, sources: SourceTable) -> ynison_state.Playable:
    if not isinstance(item.raw, ynison_state.Playable):
        return _create_item(item, sources)

    known = _decode_item(item.raw, sources)
    if known == item:
        return item.raw

    changes: Dict[str, object] = {
        'playable_id': item.id,
        'album_id_optional': item.album_id,
        'title': item.title,
        'cover_url_optional': item.cover_url,
        'from_': item.analytics.from_,
        'navigation_id_optional': item.analytics.navigation_id,
        'playback_action_id_optional': item.analytics.playback_action_id,
    }

    if known.type is not item.type:
        changes['playable_type'] = _ITEM_TYPES[item.type]
    if item.type is ItemType.TRACK and (known.source, known.batch_id) != (item.source, item.batch_id):
        changes['track_info'] = item.raw.track_info.evolve(
            track_source_key=sources.get_key(item.source),
            batch_id_optional=item.batch_id,
        )

    return item.raw.evolve(**changes)


def _create_item(item: QueueItem, sources: SourceTable) -> ynison_state.Playable:
    playable = ynison_state.Playable(
        playable_id=item.id,
        album_id_optional=item.album_id,
        playable_type=_ITEM_TYPES[item.type],
        from_=item.analytics.from_,
        title=item.title,
        cover_url_optional=item.cover_url,
        navigation_id_optional=item.analytics.navigation_id,
        playback_action_id_optional=item.analytics.playback_action_id,
    )

    if item.type is ItemType.TRACK:
        playable.track_info = ynison_state.TrackInfo(
            track_source_key=sources.get_key(item.source),
            batch_id_optional=item.batch_id,
        )

    return playable


def _encode_wave(
    base: ynison_state.PlayerQueueQueueWaveQueue,
    queue: Queue,
    sources: SourceTable,
    recommended: List[ynison_state.Playable],
) -> ynison_state.PlayerQueueQueueWaveQueue:
    options = base.entity_options.evolve(track_sources=sources.entries)

    if queue.wave is None:
        recommended = base.recommended_playable_list
    else:
        session = options.wave_entity_optional.evolve(
            session_id=queue.wave.session_id,
            seeds=list(queue.wave.seeds),
        )
        options = options.evolve(wave_entity_optional=session)

    return base.evolve(
        recommended_playable_list=recommended,
        live_playable_index=queue.live_index,
        entity_options=options,
    )


def _create_queue(queue: Queue) -> ynison_state.PlayerQueue:
    context = queue.source.context if queue.source is not None else 0
    message = ynison_state.PlayerQueue(
        entity_id=encode_entity_id(queue.source),
        entity_type=encode_entity_type(queue.source),
        entity_context=ynison_state.PlayerQueueEntityContext(int(context)),
        options=ynison_state.PlayerStateOptions(repeat_mode=_REPEAT_MODES[queue.repeat_mode]),
        from_optional=queue.analytics.from_,
        filter_optional=queue.source.filter_id if queue.source is not None else None,
        navigation_id_optional=queue.analytics.navigation_id,
        playback_action_id_optional=queue.analytics.playback_action_id,
        queue=_create_typed_queue(queue),
    )

    if queue.wave is not None:
        message.adding_options_optional = ynison_state.PlayerQueuePlayerQueueOptions(
            radio_options=ynison_state.PlayerQueuePlayerQueueOptionsRadioOptions(session_id=queue.wave.session_id)
        )

    return message


def _create_typed_queue(queue: Queue) -> ynison_state.PlayerQueueQueue:
    if queue.type is QueueType.GENERATIVE:
        return ynison_state.PlayerQueueQueue(generative_queue=ynison_state.PlayerQueueQueueGenerativeQueue(id=queue.id))
    if queue.type is QueueType.FM_RADIO:
        return ynison_state.PlayerQueueQueue(fm_radio_queue=ynison_state.PlayerQueueQueueFmRadioQueue(id=queue.id))
    if queue.type is QueueType.VIDEO_CLIPS:
        return ynison_state.PlayerQueueQueue(video_wave_queue=ynison_state.PlayerQueueQueueVideoWaveQueue(id=queue.id))
    if queue.type is QueueType.LOCAL_TRACKS:
        return ynison_state.PlayerQueueQueue(
            local_tracks_queue=ynison_state.PlayerQueueQueueLocalTracksQueue().from_dict({})
        )

    return ynison_state.PlayerQueueQueue(
        wave_queue=ynison_state.PlayerQueueQueueWaveQueue(
            navigation_id_optional=queue.analytics.navigation_id,
            playback_action_id_optional=queue.analytics.playback_action_id,
        )
    )
