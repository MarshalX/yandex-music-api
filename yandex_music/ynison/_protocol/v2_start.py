"""Запуск источников второй версии протокола: треки находит активное устройство."""

import logging
from dataclasses import replace
from typing import Optional, Tuple, Union

from yandex_music.exceptions import YnisonUnsupportedError
from yandex_music.ynison._core.commands import StartCommand
from yandex_music.ynison._protocol.v2_queue import decode_repeat_mode, encode_repeat_mode
from yandex_music.ynison._protocol.v2_sources import decode_analytics, decode_source, encode_analytics, encode_phonoteka
from yandex_music.ynison.models import v2
from yandex_music.ynison.playback import ItemType, QueueItem, RepeatMode, Source, SourceType, StartOptions

logger = logging.getLogger('yandex_music.ynison')


def encode_start(command: StartCommand) -> v2.PerformPlaybackRequestCommand:
    """Собирает команду запуска источника.

    Args:
        command: Команда.

    Returns:
        :obj:`yandex_music.ynison.models.v2.PerformPlaybackRequestCommand`: Команда второй версии протокола.

    Raises:
        :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если такой источник запустить нельзя.
    """
    source = command.source
    options = command.options
    phonoteka = encode_phonoteka(source)
    request = v2.PerformPlaybackRequestCommand(analytics_context=encode_analytics(source.analytics))

    if source.type is SourceType.ALBUM:
        request.play_album = v2.PlayAlbumRequest(album=phonoteka.album, start_options=_encode_start_options(options))
    elif source.type is SourceType.PLAYLIST:
        request.play_playlist = v2.PlayPlaylistRequest(
            playlist=phonoteka.playlist,
            start_options=_encode_start_options(options),
        )
    elif source.type is SourceType.ARTIST:
        request.play_artist = v2.PlayArtistRequest(
            artist=phonoteka.artist, start_options=_encode_start_options(options)
        )
    elif source.type is SourceType.WAVE:
        request.play_wave = _encode_wave(source, options)
    elif source.type is SourceType.GENERATIVE:
        request.play_generative = v2.PlayGenerativeRequest(stream_name=source.id)
    elif source.type is SourceType.VIDEO_CLIPS:
        request.play_video_clips = v2.PlayVideoClipsRequest(
            queue_kind=source.id,
            video_clip_ids=[item.id for item in options.items],
            initial_index=options.index,
        )
    elif source.type is SourceType.FM_RADIO:
        request.play_fm_radio = v2.PlayFmRadioRequest(stream_slug=source.id)
    else:
        raise YnisonUnsupportedError(f'Ynison v2 не запускает источник {source.type.value}')

    return request


def decode_start(message: v2.PerformPlaybackRequestCommand) -> Optional[StartCommand]:
    """Разбирает команду запуска источника.

    Args:
        message: Команда второй версии протокола.

    Returns:
        :obj:`yandex_music.ynison._core.commands.StartCommand` | :obj:`None`: Команда или :obj:`None`,
            если источник неизвестен библиотеке.
    """
    analytics = decode_analytics(message.analytics_context)
    command = _decode_collection(message.request)

    if command is None:
        command = _decode_stream(message.request)
    if command is None:
        return None

    return replace(command, source=replace(command.source, analytics=analytics))


def encode_track_id(item: QueueItem) -> v2.Track:
    """Собирает идентификатор трека.

    Args:
        item: Элемент очереди.

    Returns:
        :obj:`yandex_music.ynison.models.v2.Track`: Идентификаторы трека и альбома.
    """
    return v2.Track(id=item.id, album_id=item.album_id)


def decode_track_id(message: v2.Track) -> QueueItem:
    """Разбирает идентификатор трека.

    Args:
        message: Идентификаторы трека и альбома.

    Returns:
        :obj:`yandex_music.ynison.playback.QueueItem`: Элемент очереди.
    """
    return QueueItem(id=message.id, album_id=message.album_id)


def encode_shuffle_mode(is_enabled: bool) -> v2.ShuffleMode:
    """Собирает режим перемешивания.

    Args:
        is_enabled: Включено ли перемешивание.

    Returns:
        :obj:`yandex_music.ynison.models.v2.ShuffleMode`: Режим второй версии протокола.
    """
    return v2.ShuffleMode.SHUFFLE_MODE_ON if is_enabled else v2.ShuffleMode.SHUFFLE_MODE_OFF_BY_DEFAULT


def _decode_collection(request: object) -> Optional[StartCommand]:
    if isinstance(request, v2.PlayAlbumRequest):
        album = request.album if request.album is not None else v2.Album()

        return StartCommand(
            _decode_phonoteka(v2.PhonotekaSource(album=album)), _decode_start_options(request.start_options)
        )
    if isinstance(request, v2.PlayPlaylistRequest):
        playlist = request.playlist if request.playlist is not None else v2.Playlist()
        source = _decode_phonoteka(v2.PhonotekaSource(playlist=playlist))

        return StartCommand(source, _decode_start_options(request.start_options))
    if isinstance(request, v2.PlayArtistRequest):
        artist = request.artist if request.artist is not None else v2.Artist()

        return StartCommand(
            _decode_phonoteka(v2.PhonotekaSource(artist=artist)), _decode_start_options(request.start_options)
        )

    return None


def _decode_stream(request: object) -> Optional[StartCommand]:
    if isinstance(request, v2.PlayWaveRequest):
        return StartCommand(Source.wave(request.seeds), _decode_wave_options(request))
    if isinstance(request, v2.PlayGenerativeRequest):
        return StartCommand(Source.generative(request.stream_name))
    if isinstance(request, v2.PlayVideoClipsRequest):
        clips = tuple(QueueItem(id=clip_id, type=ItemType.VIDEO_CLIP) for clip_id in request.video_clip_ids)

        return StartCommand(
            Source.video_clips(request.queue_kind), StartOptions(index=request.initial_index, items=clips)
        )
    if isinstance(request, v2.PlayFmRadioRequest):
        return StartCommand(Source.fm_radio(request.stream_slug))

    return None


def _decode_phonoteka(message: v2.PhonotekaSource) -> Source:
    return decode_source(v2.TrackSource(phonoteka_source=message))


def _encode_start_options(options: StartOptions) -> v2.PhonotekaStartOptions:
    return v2.PhonotekaStartOptions(
        initial_index=options.index,
        initial_position_ms=_encode_position(options),
        repeat_mode=encode_repeat_mode(options.repeat_mode),
        shuffle_mode=encode_shuffle_mode(options.shuffle),
    )


def _decode_start_options(message: Optional[v2.PhonotekaStartOptions]) -> StartOptions:
    if message is None:
        return StartOptions()

    return StartOptions(
        index=message.initial_index,
        position_ms=message.initial_position_ms if message.initial_position_ms is not None else 0,
        repeat_mode=_decode_start_repeat(message),
        shuffle=_decode_start_shuffle(message),
    )


def _decode_start_repeat(message: Union[v2.PhonotekaStartOptions, v2.PlayWaveRequest]) -> RepeatMode:
    if message.repeat_mode is v2.RepeatMode.UNRECOGNIZED:
        logger.warning('Ynison v2: запуск без повтора, режим неизвестен: %s', message.to_dict()['repeat_mode'])

    return decode_repeat_mode(message.repeat_mode)


def _decode_start_shuffle(message: Union[v2.PhonotekaStartOptions, v2.PlayWaveRequest]) -> bool:
    if message.shuffle_mode is v2.ShuffleMode.UNRECOGNIZED:
        logger.warning('Ynison v2: запуск без shuffle, режим неизвестен: %s', message.to_dict()['shuffle_mode'])

    return message.shuffle_mode is v2.ShuffleMode.SHUFFLE_MODE_ON


def _encode_wave(source: Source, options: StartOptions) -> v2.PlayWaveRequest:
    request = v2.PlayWaveRequest(
        seeds=list(source.seeds),
        playable_list=[encode_track_id(item) for item in options.items],
        recommended_playables=[encode_track_id(item) for item in options.recommended],
        repeat_mode=encode_repeat_mode(options.repeat_mode),
        shuffle_mode=encode_shuffle_mode(options.shuffle),
    )

    is_from_known = options.index is None and len(options.recommended) > 0
    if options.from_recommendation or len(options.items) == 0 or is_from_known:
        request.start_from_recommended_track = v2.StartFromRecommendedTrack()
    elif options.index is None:
        request.start_from_last_playable = v2.StartFromLastPlayable(initial_position_ms=_encode_position(options))
    else:
        request.start_from_index = v2.StartFromIndex(
            initial_index=options.index,
            live_index=options.live_index if options.live_index is not None else options.index,
            initial_position_ms=_encode_position(options),
        )

    return request


def _decode_wave_options(message: v2.PlayWaveRequest) -> StartOptions:
    index, position_ms = _decode_wave_start(message)

    return StartOptions(
        index=index,
        position_ms=position_ms if position_ms is not None else 0,
        repeat_mode=_decode_start_repeat(message),
        shuffle=_decode_start_shuffle(message),
        items=tuple(decode_track_id(track) for track in message.playable_list),
        recommended=tuple(decode_track_id(track) for track in message.recommended_playables),
        live_index=_decode_live_index(message.start_from_index),
        from_recommendation=message.start_from_recommended_track is not None,
    )


def _decode_live_index(message: Optional[v2.StartFromIndex]) -> Optional[int]:
    if message is None or message.live_index == message.initial_index:
        return None

    return message.live_index


def _decode_wave_start(message: v2.PlayWaveRequest) -> Tuple[Optional[int], Optional[int]]:
    if message.start_from_index is not None:
        return message.start_from_index.initial_index, message.start_from_index.initial_position_ms

    if message.start_from_last_playable is not None:
        index = len(message.playable_list) - 1 if len(message.playable_list) > 0 else None

        return index, message.start_from_last_playable.initial_position_ms

    return None, None


def _encode_position(options: StartOptions) -> Optional[int]:
    return options.position_ms if options.position_ms > 0 else None
