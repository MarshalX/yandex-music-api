"""Очередь волны и её продолжение."""

from dataclasses import replace
from typing import Iterable, List, Optional, Sequence, Set

from yandex_music import RotorSession
from yandex_music import Sequence as RotorSequence
from yandex_music.exceptions import YnisonError
from yandex_music.ynison._sources.collection import make_item
from yandex_music.ynison.playback import Queue, QueueItem, Source, StartOptions, WaveSession

_HISTORY_SIZE = 100


def get_history(items: Sequence[QueueItem]) -> List[str]:
    """Возвращает треки, которые сервер не должен рекомендовать повторно.

    Args:
        items: Элементы очереди.

    Returns:
        :obj:`list` из :obj:`str`: Идентификаторы последних треков каталога вида `id:album_id`.
    """
    return [get_track_id(item) for item in items if is_catalogue_track(item)][-_HISTORY_SIZE:]


def is_catalogue_track(item: QueueItem) -> bool:
    """Проверяет, что трек взят из каталога, а не загружен пользователем.

    Args:
        item: Элемент очереди.

    Returns:
        :obj:`bool`: Можно ли передавать трек сервису рекомендаций.
    """
    return item.id.isdigit()


def get_track_id(item: QueueItem) -> str:
    """Возвращает идентификатор трека вместе с альбомом.

    Args:
        item: Элемент очереди.

    Returns:
        :obj:`str`: `id:album_id` или `id`, если альбом неизвестен.
    """
    return f'{item.id}:{item.album_id}' if item.album_id is not None and item.album_id != '' else item.id


def check_wave_start(source: Source, options: StartOptions) -> None:
    """Проверяет настройки запуска до того, как создана сессия волны.

    Args:
        source: Волна.
        options: Настройки запуска.

    Raises:
        :class:`yandex_music.exceptions.YnisonError`: Если нет сидов или индекс задан без начальных треков.
    """
    if len(source.seeds) == 0:
        raise YnisonError('Для запуска волны нужен хотя бы один сид')

    has_known = len(options.items) > 0 or options.from_recommendation
    if not has_known and options.index is not None and options.index != 0:
        raise YnisonError(f'Индекс {options.index} не подходит: у волны не заданы начальные треки (StartOptions.items)')


def make_wave_queue(source: Source, options: StartOptions, session: Optional[RotorSession]) -> Queue:
    """Собирает очередь волны.

    Без начальных треков в очереди один трек, остальные ждут в рекомендациях. С начальными треками играет
    трек по индексу, а без индекса первый из заданных рекомендаций или последний начальный. Настройка
    `from_recommendation` начинает с первой рекомендации в любом случае.

    Args:
        source: Волна.
        options: Настройки запуска.
        session: Созданная сессия.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь.

    Raises:
        :class:`yandex_music.exceptions.YnisonError`: Если сессия не создана, слушать нечего или индекс вне очереди.
    """
    if session is None or session.radio_session_id is None or session.radio_session_id == '':
        raise YnisonError('Сервер не создал сессию волны')

    known = (*options.items, *options.recommended)
    received = make_wave_items(session.sequence, session.batch_id, source, known)

    items = list(options.items)
    recommended = [*options.recommended, *received]
    is_from_known = options.index is None and len(options.recommended) > 0
    is_recommendation_first = options.from_recommendation or len(items) == 0 or is_from_known

    if options.from_recommendation and len(recommended) == 0:
        raise YnisonError('В волне нет рекомендаций, с которых можно начать')
    if is_recommendation_first and len(recommended) > 0:
        items.append(recommended.pop(0))
    if len(items) == 0:
        raise YnisonError('В волне нет доступных треков')

    has_index = len(options.items) > 0 and not options.from_recommendation
    current_index = options.index if has_index and options.index is not None else len(items) - 1
    if not 0 <= current_index < len(items):
        raise YnisonError(f'Индекс {current_index} вне очереди из {len(items)} треков')

    queue = Queue.from_items(
        items,
        source=source,
        current_index=current_index,
        repeat_mode=options.repeat_mode,
        wave=WaveSession(
            session.radio_session_id, source.seeds, tuple(item.with_source(source) for item in recommended)
        ),
    )

    live_index = options.live_index if has_index and options.live_index is not None else current_index
    live_index = min(max(live_index, current_index), len(items) - 1)

    return replace(queue, live_index=live_index, analytics=source.analytics)


def make_wave_items(
    sequence: Optional[Iterable[RotorSequence]],
    batch_id: Optional[str],
    source: Source,
    known: Iterable[QueueItem],
) -> List[QueueItem]:
    """Создаёт элементы очереди из доступных треков пачки.

    Args:
        sequence: Последовательность из ответа API.
        batch_id: Идентификатор пачки.
        source: Волна.
        known: Элементы, повторы которых не нужны.

    Returns:
        :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem`: Элементы без повторов.
    """
    seen: Set[str] = {item.id for item in known}
    items: List[QueueItem] = []

    for link in sequence if sequence is not None else ():
        item = make_item(link.track)

        if item is None or item.id in seen:
            continue

        seen.add(item.id)
        items.append(replace(item, batch_id=batch_id, source=source, analytics=source.analytics))

    return items
