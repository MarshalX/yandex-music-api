"""Очередь из альбома, плейлиста, артиста и похожих треков."""

import logging
import secrets
from dataclasses import replace
from typing import Dict, List, Optional, Sequence, Tuple

from yandex_music import Album, Playlist, Track
from yandex_music.exceptions import YnisonError
from yandex_music.ynison.playback import Queue, QueueItem, Source, StartOptions

logger = logging.getLogger('yandex_music.ynison')

TRACKS_BATCH_SIZE = 250
"""Сколько треков запрашивается за один раз."""

ARTIST_PAGE_SIZE = 1000
"""Сколько идентификаторов треков артиста запрашивается за один раз."""


def split_playlist_id(playlist_id: str) -> Optional[Tuple[str, str]]:
    """Разделяет идентификатор плейлиста вида `uid:kind`.

    Args:
        playlist_id: Идентификатор плейлиста.

    Returns:
        :obj:`tuple` из :obj:`str` | :obj:`None`: Владелец и номер плейлиста или :obj:`None`, если это UUID.
    """
    owner, separator, kind = playlist_id.partition(':')

    return (owner, kind) if separator != '' else None


def make_track_batches(track_ids: Sequence[str]) -> List[List[str]]:
    """Делит идентификаторы на пачки для запросов.

    Args:
        track_ids: Идентификаторы треков.

    Returns:
        :obj:`list` из :obj:`list` из :obj:`str`: Пачки в исходном порядке.
    """
    return [list(track_ids[start : start + TRACKS_BATCH_SIZE]) for start in range(0, len(track_ids), TRACKS_BATCH_SIZE)]


def get_album_tracks(album: Album) -> List[Track]:
    """Возвращает треки всех дисков альбома.

    Args:
        album: Альбом с треками.

    Returns:
        :obj:`list` из :obj:`yandex_music.Track`: Треки по порядку.
    """
    if album.volumes is None:
        return []

    return [track for volume in album.volumes for track in volume]


def get_missing_track_ids(playlist: Playlist) -> List[str]:
    """Находит треки плейлиста, о которых известен только идентификатор.

    Args:
        playlist: Плейлист.

    Returns:
        :obj:`list` из :obj:`str`: Идентификаторы для запроса.
    """
    return [short.track_id for short in playlist.tracks if short.track is None]


def make_playlist_items(playlist: Playlist, loaded: Sequence[Track]) -> List[Optional[QueueItem]]:
    """Создаёт элементы очереди из плейлиста.

    Args:
        playlist: Плейлист.
        loaded: Треки, полученные отдельным запросом.

    Returns:
        :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem` | :obj:`None`: Элементы по порядку.
            :obj:`None` на месте недоступных треков.
    """
    known: Dict[str, Track] = _index_tracks(loaded)
    items: List[Optional[QueueItem]] = []

    for short in playlist.tracks:
        track = short.track if short.track is not None else known.get(str(short.id))
        item = make_item(track)

        if item is not None and short.album_id is not None:
            item = replace(item, album_id=f'{short.album_id}')

        items.append(item)

    return items


def make_items(track_ids: Sequence[str], loaded: Sequence[Track]) -> List[Optional[QueueItem]]:
    """Создаёт элементы очереди в порядке идентификаторов.

    Args:
        track_ids: Идентификаторы треков.
        loaded: Полученные треки.

    Returns:
        :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem` | :obj:`None`: Элементы по порядку.
            :obj:`None` на месте недоступных треков.
    """
    known: Dict[str, Track] = _index_tracks(loaded)

    return [make_item(known.get(_get_plain_id(track_id))) for track_id in track_ids]


def check_loaded_tracks(track_ids: Sequence[str], loaded: Sequence[Track]) -> None:
    """Проверяет, что сервер вернул запрошенные треки.

    Пустой ответ на полную пачку считается сбоем сервера. В короткой пачке треки могли быть удалены,
    поэтому их число только записывается в журнал.

    Args:
        track_ids: Запрошенная пачка идентификаторов.
        loaded: Полученные треки.

    Raises:
        :class:`yandex_music.exceptions.YnisonError`: Если на полную пачку не пришло ни одного трека.
    """
    if len(loaded) == 0 and len(track_ids) >= TRACKS_BATCH_SIZE:
        raise YnisonError(f'Сервер не вернул ни одного трека из {len(track_ids)}')

    known = _index_tracks(loaded)
    missing_count = sum(1 for track_id in track_ids if _get_plain_id(track_id) not in known)
    if missing_count > 0:
        logger.warning('Ynison: сервер не вернул треков: %d из %d', missing_count, len(track_ids))


def _index_tracks(tracks: Sequence[Track]) -> Dict[str, Track]:
    """Сопоставляет треки с идентификаторами. Вместо запрошенного трека сервер может вернуть замену с `real_id`."""
    replaced = {str(track.real_id): track for track in tracks if track.real_id is not None}

    return {**replaced, **{str(track.id): track for track in tracks}}


def _get_plain_id(track_id: str) -> str:
    return track_id.partition(':')[0]


def make_item(track: Optional[Track]) -> Optional[QueueItem]:
    """Создаёт элемент очереди, если трек можно слушать.

    Args:
        track: Трек.

    Returns:
        :obj:`yandex_music.ynison.playback.QueueItem` | :obj:`None`: Элемент или :obj:`None`.
    """
    if track is None or track.available is False:
        return None

    return QueueItem.from_track(track)


def make_queue(source: Source, options: StartOptions, items: Sequence[Optional[QueueItem]]) -> Queue:
    """Собирает очередь и выбирает первый трек.

    Недоступные треки в очередь не попадают. Если начать нужно с недоступного, берётся следующий за ним
    и играет с начала.

    Args:
        source: Источник.
        options: Настройки запуска.
        items: Элементы в порядке источника. :obj:`None` на месте недоступных треков.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь.

    Raises:
        :class:`yandex_music.exceptions.YnisonError`: Если слушать нечего или индекс вне источника.
    """
    playable = [item for item in items if item is not None]
    if len(playable) == 0:
        raise YnisonError(f'В источнике {source.type.value} {source.id} нет доступных треков')

    queue = Queue.from_items(
        [replace(item, analytics=source.analytics) for item in playable],
        source=source,
        current_index=_select_index(options, items, len(playable)),
        repeat_mode=options.repeat_mode,
    )

    is_start_replaced = options.index is not None and items[options.index] is None

    return replace(queue, analytics=source.analytics, is_start_replaced=is_start_replaced)


def _select_index(options: StartOptions, items: Sequence[Optional[QueueItem]], playable_count: int) -> int:
    if options.index is None:
        return secrets.randbelow(playable_count) if options.shuffle else 0

    if not 0 <= options.index < len(items):
        raise YnisonError(f'Индекс {options.index} вне источника из {len(items)} треков')

    skipped = sum(1 for item in items[: options.index] if item is not None)

    return min(skipped, playable_count - 1)
