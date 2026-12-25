"""Отчёты API из событий прослушивания."""

from datetime import datetime, timezone
from typing import List, Optional, Tuple

from yandex_music import Play, SessionEvent
from yandex_music.ynison._reports.delivery import Delivery
from yandex_music.ynison._reports.feedback_delivery import FeedbackDelivery
from yandex_music.ynison._reports.play_delivery import PlayDelivery
from yandex_music.ynison._reports.play_event import PlayEvent, PlayEventKind
from yandex_music.ynison._reports.progress_delivery import ProgressDelivery
from yandex_music.ynison._reports.tracked_play import ChangeReason, TrackedPlay
from yandex_music.ynison._sources.wave import get_track_id, is_catalogue_track
from yandex_music.ynison.playback import Analytics, Source, SourceType

_CONTEXTS = {
    SourceType.ALBUM: 'album',
    SourceType.ARTIST: 'artist',
    SourceType.PLAYLIST: 'playlist',
}


def make_deliveries(event: PlayEvent, default_from: str, is_wave_started: bool = False) -> List[Delivery]:
    """Создаёт отчёты о событии прослушивания.

    Args:
        event: Событие.
        default_from: Место запуска, если в очереди оно не указано.
        is_wave_started: Отправлялось ли начало этой волны.

    Returns:
        :obj:`list` из :obj:`Delivery`: Отчёты по порядку.
    """
    play = event.play
    from_ = _get_analytics(play).from_
    from_ = from_ if from_ != '' else default_from

    if event.kind is PlayEventKind.PROGRESS:
        return _make_progress(event)
    if event.kind is PlayEventKind.STARTED:
        return [PlayDelivery(_make_play(event, from_)), *_make_start_feedback(event, from_, is_wave_started)]

    return [
        PlayDelivery(_make_play(event, from_)),
        *_make_end_feedback(event, from_),
        *_make_progress(event),
    ]


def _make_play(event: PlayEvent, from_: str) -> Play:
    play = event.play
    is_start = event.kind is PlayEventKind.STARTED
    analytics = _get_analytics(play)
    context, context_item = _get_context(play)
    is_wave = _is_wave_item(play)
    is_playlist = context == 'playlist' and context_item is not None and ':' in context_item

    return Play(
        from_=from_,
        play_id=play.id,
        track_id=play.item.id,
        album_id=play.item.album_id,
        playlist_id=context_item if is_playlist else None,
        timestamp=_to_iso(event.at_ms),
        start_timestamp=_to_iso(play.started_ms),
        total_played_seconds=0 if is_start else _to_seconds(play.played_ms),
        start_position_seconds=_to_seconds(play.start_position_ms),
        end_position_seconds=0 if is_start else _to_seconds(play.position_ms),
        track_length_seconds=_to_seconds(play.duration_ms),
        change_reason=event.reason.value if event.reason is not None else None,
        context=context,
        context_item=context_item,
        radio_session_id=play.queue.wave.session_id if is_wave and play.queue.wave is not None else None,
        batch_id=play.item.batch_id,
        navigation_id=analytics.navigation_id,
        playback_action_id=analytics.playback_action_id,
        from_cache=False,
        seek=play.was_seeked,
        pause=play.was_paused,
        is_repeated=play.is_repeated,
        is_live_playable_index=play.queue.wave is not None and play.queue.current_index == play.queue.live_index,
    )


def _make_start_feedback(event: PlayEvent, from_: str, is_wave_started: bool) -> List[Delivery]:
    play = event.play
    if play.queue.wave is None or not _has_feedback(play):
        return []

    timestamp = _to_iso(event.at_ms)
    session_id = play.queue.wave.session_id
    started = FeedbackDelivery(
        session_id, SessionEvent('trackStarted', timestamp, get_track_id(play.item)), from_, play.item.batch_id
    )

    previous = play.queue.items[: play.queue.current_index]
    if is_wave_started or any(item.batch_id is not None for item in previous):
        return [started]

    return [FeedbackDelivery(session_id, SessionEvent('radioStarted', timestamp, from_=from_), from_), started]


def _make_end_feedback(event: PlayEvent, from_: str) -> List[Delivery]:
    play = event.play
    if play.queue.wave is None or not _has_feedback(play) or event.reason is ChangeReason.IN_PROGRESS:
        return []

    is_finished = event.reason is ChangeReason.FINISH
    session_event = SessionEvent(
        'trackFinished' if is_finished else 'skip',
        _to_iso(event.at_ms),
        get_track_id(play.item),
        _to_seconds(play.played_ms),
        track_length_seconds=_to_seconds(play.duration_ms) if is_finished and play.duration_ms > 0 else None,
    )

    return [FeedbackDelivery(play.queue.wave.session_id, session_event, from_, play.item.batch_id)]


def _make_progress(event: PlayEvent) -> List[Delivery]:
    play = event.play
    duration_sec = play.duration_ms // 1000
    if duration_sec == 0:
        return []

    return [ProgressDelivery(play.item.id, play.position_ms // 1000, duration_sec, _to_iso(event.at_ms))]


def _has_feedback(play: TrackedPlay) -> bool:
    return play.item.batch_id is not None and is_catalogue_track(play.item)


def _is_wave_item(play: TrackedPlay) -> bool:
    source = _get_source(play)

    return play.item.batch_id is not None or (source is not None and source.type is SourceType.WAVE)


def _get_source(play: TrackedPlay) -> Optional[Source]:
    return play.item.source if play.item.source is not None else play.queue.source


def _get_context(play: TrackedPlay) -> Tuple[str, Optional[str]]:
    if _is_wave_item(play):
        seeds = play.queue.wave.seeds if play.queue.wave is not None else ()

        return 'radio', ','.join(seeds) if len(seeds) > 0 else None

    source = _get_source(play)
    if source is None or source.type not in _CONTEXTS:
        return 'various', None

    return _CONTEXTS[source.type], source.id


def _get_analytics(play: TrackedPlay) -> Analytics:
    candidates = [play.item.analytics, play.queue.analytics]
    if play.item.source is not None:
        candidates.insert(1, play.item.source.analytics)

    return Analytics(
        from_=next((item.from_ for item in candidates if item.from_ != ''), ''),
        navigation_id=next((item.navigation_id for item in candidates if item.navigation_id is not None), None),
        playback_action_id=next(
            (item.playback_action_id for item in candidates if item.playback_action_id is not None), None
        ),
    )


def _to_seconds(value_ms: int) -> float:
    return round(value_ms / 1000, 3)


def _to_iso(value_ms: int) -> str:
    moment = datetime.fromtimestamp(value_ms / 1000, tz=timezone.utc)

    return moment.isoformat(timespec='milliseconds').replace('+00:00', 'Z')
