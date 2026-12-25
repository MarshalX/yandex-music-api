"""Навигация по очереди и её правки: чистые функции над :class:`yandex_music.ynison.playback.Queue`."""

import random
from dataclasses import replace
from typing import Callable, List, Optional, Sequence, Set, Tuple

from yandex_music.exceptions import YnisonQueueBoundaryError, YnisonUnsupportedError
from yandex_music.ynison.playback import Queue, QueueItem, QueueType

_EDITABLE_TYPES = (QueueType.EMPTY, QueueType.TRACKS)


def is_valid_order(order: Sequence[int], size: int) -> bool:
    """Проверяет, что порядок воспроизведения содержит каждый индекс ровно один раз.

    Args:
        order: Порядок воспроизведения.
        size: Размер очереди.

    Returns:
        :obj:`bool`: Является ли порядок перестановкой индексов очереди.
    """
    if len(order) != size:
        return False

    seen = bytearray(size)
    for index in order:
        if not 0 <= index < size or seen[index] == 1:
            return False
        seen[index] = 1

    return True


def normalize(queue: Queue) -> Queue:
    """Приводит очередь к инвариантам протокола.

    Непригодная перестановка отбрасывается, индексы ограничиваются размером очереди.

    Args:
        queue: Очередь, полученная от сервера или приложения.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь с верными индексами.
    """
    size = len(queue.items)
    shuffle = queue.shuffle if queue.shuffle is not None and is_valid_order(queue.shuffle, size) else None

    if size == 0:
        return replace(queue, current_index=-1, live_index=-1, shuffle=None)

    current_index = min(max(queue.current_index, -1), size - 1)
    live_index = min(max(queue.live_index, current_index), size - 1) if queue.wave is not None else size

    return replace(queue, current_index=current_index, live_index=live_index, shuffle=shuffle)


def get_play_order(queue: Queue) -> Sequence[int]:
    """Возвращает индексы элементов в порядке воспроизведения.

    Args:
        queue: Очередь.

    Returns:
        Перестановка индексов или обычный порядок, если перемешивание выключено.
    """
    return queue.shuffle if queue.shuffle is not None else range(len(queue.items))


def find_neighbour(queue: Queue, delta: int, wrap: bool = False) -> Optional[int]:
    """Находит элемент рядом с текущим в порядке воспроизведения.

    Args:
        queue: Очередь.
        delta: Сдвиг: `1` для следующего элемента, `-1` для предыдущего.
        wrap: Переходить ли через край очереди.

    Returns:
        :obj:`int` | :obj:`None`: Индекс в исходном порядке или :obj:`None`, если элемента нет.
    """
    if queue.current_item is None:
        return None

    order = get_play_order(queue)
    position = order.index(queue.current_index) + delta

    if wrap:
        position %= len(order)

    return order[position] if 0 <= position < len(order) else None


def select(queue: Queue, index: int) -> Queue:
    """Делает элемент текущим.

    Args:
        queue: Очередь.
        index: Индекс в исходном порядке.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь с новым текущим элементом.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекс вне очереди.
    """
    _require_index(queue, index)
    live_index = max(queue.live_index, index) if queue.wave is not None else len(queue.items)

    return replace(queue, current_index=index, live_index=live_index)


def has_recommendation(queue: Queue) -> bool:
    """Проверяет, известен ли следующий рекомендованный трек.

    Args:
        queue: Очередь.

    Returns:
        :obj:`bool`: Есть ли рекомендация волны.
    """
    return queue.wave is not None and len(queue.wave.recommended) > 0


def take_recommendation(queue: Queue) -> Queue:
    """Переносит следующую рекомендацию волны в конец очереди и делает её текущей.

    Args:
        queue: Очередь.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь, продолженная рекомендацией.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если рекомендаций нет.
    """
    if queue.wave is None or len(queue.wave.recommended) == 0:
        raise YnisonQueueBoundaryError('В очереди нет следующего трека')

    item, *remaining = queue.wave.recommended
    size = len(queue.items)
    wave = replace(queue.wave, recommended=tuple(remaining))
    shuffle = (*queue.shuffle, size) if queue.shuffle is not None else None

    return replace(
        queue,
        type=QueueType.TRACKS,
        items=(*queue.items, item),
        current_index=size,
        live_index=size,
        shuffle=shuffle,
        wave=wave,
    )


def add_recommendations(queue: Queue, items: Sequence[QueueItem], is_finished: bool = False) -> Queue:
    """Дополняет рекомендации волны.

    Args:
        queue: Очередь с сессией волны.
        items: Полученные рекомендации. Подходящие выбирает :func:`choose_recommendations`.
        is_finished: Доиграла ли очередь до конца.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь с новыми рекомендациями.
    """
    if queue.wave is None:
        return queue

    recommended = (*queue.wave.recommended, *choose_recommendations(queue, items, is_finished))

    return replace(queue, wave=replace(queue.wave, recommended=recommended))


def choose_recommendations(queue: Queue, items: Sequence[QueueItem], is_finished: bool) -> List[QueueItem]:
    """Выбирает рекомендации, которые продолжат волну.

    Трек, который ещё впереди, пропускается: он мог попасть в очередь, пока приложение запрашивало
    рекомендации. Уже сыгранные треки подходят, только если новых нет совсем, иначе волна остановилась бы.
    Последний трек доигравшей очереди повторяется, если не подошёл ни один другой.

    Args:
        queue: Очередь с сессией волны.
        items: Полученные рекомендации.
        is_finished: Доиграла ли очередь до конца.

    Returns:
        :obj:`list` из :obj:`yandex_music.ynison.playback.QueueItem`: Подходящие рекомендации.
    """
    known = _get_upcoming_ids(queue)
    if queue.wave is not None:
        known.update(item.id for item in queue.wave.recommended)

    queued = {item.id for item in queue.items}
    suitable = [item for item in items if item.id not in known]
    fresh = [item for item in suitable if item.id not in queued]

    if len(fresh) > 0:
        return fresh
    if len(suitable) > 0 or not is_finished or queue.current_item is None:
        return suitable

    return [item for item in items if item.id == queue.current_item.id]


def drop_queued_recommendations(queue: Queue) -> Queue:
    """Убирает рекомендации волны, которые уже стоят в очереди впереди.

    Такой трек добавили из уже полученных рекомендаций. Без этого он сыграл бы дважды.

    Args:
        queue: Очередь.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь, рекомендации которой не повторяют текущий
            и следующие элементы.
    """
    if queue.wave is None or len(queue.wave.recommended) == 0:
        return queue

    upcoming = _get_upcoming_ids(queue)
    recommended = tuple(item for item in queue.wave.recommended if item.id not in upcoming)

    return replace(queue, wave=replace(queue.wave, recommended=recommended))


def insert(queue: Queue, items: Sequence[QueueItem], at: Optional[int] = None) -> Queue:
    """Вставляет элементы в очередь.

    При перемешивании элементы, вставленные сразу после текущего, играют следующими,
    остальные попадают в конец порядка воспроизведения. Вставленные впереди элементы убираются
    из рекомендаций волны.

    Args:
        queue: Очередь.
        items: Новые элементы.
        at: Индекс в исходном порядке, перед которым вставить. По умолчанию конец очереди.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь с новыми элементами.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекс вне очереди.
        :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если очередь этого типа нельзя править.
    """
    _require_editable(queue)
    size = len(queue.items)
    count = len(items)
    index = at if at is not None else size

    if not 0 <= index <= size:
        raise YnisonQueueBoundaryError(f'Нельзя вставить на место {index} в очередь из {size} элементов')
    if count == 0:
        return queue

    def shift(old_index: int) -> int:
        return old_index + count if old_index >= index else old_index

    current_index = shift(queue.current_index) if size > 0 else 0
    live_index = max(shift(queue.live_index), current_index) if queue.wave is not None else size + count

    extended = replace(
        queue,
        type=QueueType.TRACKS,
        items=(*queue.items[:index], *items, *queue.items[index:]),
        current_index=current_index,
        live_index=live_index,
        shuffle=_insert_into_order(queue, index, count, shift),
    )

    return drop_queued_recommendations(extended)


def remove(queue: Queue, indices: Sequence[int]) -> Queue:
    """Удаляет элементы из очереди за одну правку.

    Если удалён текущий элемент, им становится следующий оставшийся в порядке воспроизведения,
    а если такого нет, то предыдущий.

    Args:
        queue: Очередь.
        indices: Индексы в исходном порядке до правки.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь без удалённых элементов.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекс вне очереди или повторяется.
        :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если очередь этого типа нельзя править.
    """
    _require_editable(queue)
    removed = set(indices)

    if len(removed) != len(indices):
        raise YnisonQueueBoundaryError('Индексы удаляемых элементов повторяются')
    for index in removed:
        _require_index(queue, index)
    if len(removed) == 0:
        return queue
    if len(removed) == len(queue.items):
        return _clear(queue)

    survivors = [index for index in range(len(queue.items)) if index not in removed]
    new_indices = {old_index: new_index for new_index, old_index in enumerate(survivors)}
    current_index = new_indices[_find_survivor(queue, removed)] if queue.current_item is not None else -1
    live_index = len(survivors)

    if queue.wave is not None:
        reached = sum(1 for index in survivors if index <= queue.live_index)
        live_index = max(reached - 1, current_index)

    return replace(
        queue,
        items=tuple(queue.items[index] for index in survivors),
        current_index=current_index,
        live_index=live_index,
        shuffle=_map_order(queue, new_indices.get),
    )


def move(queue: Queue, from_index: int, to_index: int) -> Queue:
    """Перемещает элемент очереди.

    Args:
        queue: Очередь.
        from_index: Индекс элемента в исходном порядке до правки.
        to_index: Индекс этого же элемента после правки.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь с перемещённым элементом.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если индекс вне очереди.
        :class:`yandex_music.exceptions.YnisonUnsupportedError`: Если очередь этого типа нельзя править.
    """
    _require_editable(queue)
    _require_index(queue, from_index)
    _require_index(queue, to_index)

    items = list(queue.items)
    items.insert(to_index, items.pop(from_index))

    def shift(old_index: int) -> int:
        if old_index == from_index:
            return to_index
        if from_index < old_index <= to_index:
            return old_index - 1
        if to_index <= old_index < from_index:
            return old_index + 1

        return old_index

    current_index = shift(queue.current_index)
    live_index = max(shift(queue.live_index), current_index) if queue.wave is not None else len(items)

    return replace(
        queue,
        items=tuple(items),
        current_index=current_index,
        live_index=live_index,
        shuffle=_map_order(queue, shift),
    )


def set_shuffle(queue: Queue, enabled: bool, rng: random.Random) -> Queue:
    """Включает или выключает перемешивание.

    Новый порядок начинается с текущего элемента.

    Args:
        queue: Очередь.
        enabled: Включить ли перемешивание.
        rng: Источник случайности.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Очередь с новым порядком воспроизведения.
    """
    if not enabled or len(queue.items) == 0:
        return replace(queue, shuffle=None)

    others = [index for index in range(len(queue.items)) if index != queue.current_index]
    rng.shuffle(others)
    order = (queue.current_index, *others) if queue.current_item is not None else tuple(others)

    return replace(queue, shuffle=order)


def is_same_item(first: Optional[QueueItem], second: Optional[QueueItem]) -> bool:
    """Проверяет, что это один и тот же трек, даже если название стало известно позже.

    Args:
        first: Первый элемент.
        second: Второй элемент.

    Returns:
        :obj:`bool`: Совпадают ли элементы.
    """
    if first is None or second is None:
        return first is second

    return (first.type, first.id, first.album_id) == (second.type, second.id, second.album_id)


def describe_current(queue: Queue, title: str, cover_url: Optional[str]) -> Queue:
    """Дополняет текущий элемент названием и обложкой, если их не было.

    Args:
        queue: Очередь.
        title: Название.
        cover_url: Ссылка на обложку.

    Returns:
        :obj:`yandex_music.ynison.playback.Queue`: Новая очередь или та же, если дополнять нечего.
    """
    current = queue.current_item
    if current is None:
        return queue

    item = replace(
        current,
        title=current.title if current.title != '' else title,
        cover_url=current.cover_url if current.cover_url is not None else cover_url,
    )
    if item == current:
        return queue

    return replace(queue, items=(*queue.items[: queue.current_index], item, *queue.items[queue.current_index + 1 :]))


def _get_upcoming_ids(queue: Queue) -> Set[str]:
    order = get_play_order(queue)
    start = order.index(queue.current_index) if queue.current_item is not None else 0

    return {queue.items[index].id for index in order[start:]}


def _require_editable(queue: Queue) -> None:
    if queue.type not in _EDITABLE_TYPES:
        raise YnisonUnsupportedError(f'Очередь типа {queue.type.value} нельзя править')


def _require_index(queue: Queue, index: int) -> None:
    if not 0 <= index < len(queue.items):
        raise YnisonQueueBoundaryError(f'Индекс {index} вне очереди из {len(queue.items)} элементов')


def _clear(queue: Queue) -> Queue:
    empty = replace(queue, type=QueueType.EMPTY, items=(), current_index=-1, live_index=-1, shuffle=None)

    return take_recommendation(empty) if has_recommendation(queue) else empty


def _find_survivor(queue: Queue, removed: Set[int]) -> int:
    order = get_play_order(queue)
    position = order.index(queue.current_index)
    candidates = (*order[position:], *reversed(order[:position]))

    return next(index for index in candidates if index not in removed)


def _insert_into_order(queue: Queue, index: int, count: int, shift: Callable[[int], int]) -> Optional[Tuple[int, ...]]:
    if queue.shuffle is None:
        return None

    order = [shift(old_index) for old_index in queue.shuffle]
    is_next = queue.current_item is not None and index == queue.current_index + 1
    position = order.index(shift(queue.current_index)) + 1 if is_next else len(order)

    return (*order[:position], *range(index, index + count), *order[position:])


def _map_order(queue: Queue, get_index: Callable[[int], Optional[int]]) -> Optional[Tuple[int, ...]]:
    if queue.shuffle is None:
        return None

    mapped: List[Optional[int]] = [get_index(index) for index in queue.shuffle]

    return tuple(index for index in mapped if index is not None)
