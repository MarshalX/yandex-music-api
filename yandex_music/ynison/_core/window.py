"""Окно очереди: на сервер уходит часть длинной очереди вокруг текущего элемента."""

from bisect import bisect_left
from collections import Counter, deque
from dataclasses import dataclass, field, replace
from difflib import SequenceMatcher
from typing import Deque, Dict, List, Optional, Sequence, Set, Tuple

from yandex_music.ynison._core.queue import get_play_order, has_recommendation, normalize
from yandex_music.ynison._core.versions import is_linked_version
from yandex_music.ynison._core.window_view import WindowView
from yandex_music.ynison.playback import Queue, QueueItem, Source, SourceType

WINDOW_LIMIT = 200
"""Наибольший размер списка треков, который могут прислать другие устройства."""

WINDOW_SIZE = 150
"""Размер отправляемого окна. Меньше предела, чтобы добавленные пультом треки не вытесняли остальные."""

_HISTORY_SIZE = 64
_GUESS_SIZE = 8
_CENTER_MARGIN = 100
_SEARCH_MARGIN = 50


@dataclass(frozen=True)
class QueueWindow:
    """Класс, представляющий отправленную часть очереди.

    Attributes:
        queue (:obj:`yandex_music.ynison.playback.Queue`): Очередь в том виде, в котором её видит сервер.
        indices (:obj:`tuple` из :obj:`int`): Индексы элементов окна в полной очереди по возрастанию.
        views (:obj:`tuple` из :obj:`yandex_music.ynison._core.window_view.WindowView`): Последние состояния,
            от которых пульт мог сделать правку, от новых к старым.
        source_items (:obj:`tuple` из :obj:`yandex_music.ynison.playback.QueueItem`): Элементы полной очереди,
            если окно показывает не всю.
    """

    queue: Queue
    indices: Tuple[int, ...]
    views: Tuple[WindowView, ...] = field(default=(), compare=False, repr=False)
    source_items: Tuple[QueueItem, ...] = field(default=(), compare=False, repr=False)

    def follow(self, previous: Optional['QueueWindow']) -> 'QueueWindow':
        """Добавляет к отправляемому окну историю предыдущих.

        Args:
            previous: Предыдущее окно или :obj:`None`. История окна другой очереди не нужна и не переносится.

        Returns:
            :obj:`yandex_music.ynison._core.window.QueueWindow`: Окно с историей.
        """
        if previous is None or not self.is_same_queue(previous):
            return self

        return replace(self, views=_join_views(_get_views(self), _get_views(previous)))

    def is_same_queue(self, other: 'QueueWindow') -> bool:
        """Проверяет, что оба окна показывают одну очередь, возможно, изменённую между отправками.

        Args:
            other: Другое окно.

        Returns:
            :obj:`bool`: Общая ли у очередей хотя бы половина элементов меньшей из них.
        """
        known = {id(item) for item in _get_source_items(self)}
        others = {id(item) for item in _get_source_items(other)}

        return len(known & others) * 2 >= max(1, min(len(known), len(others)))

    def is_edited_by(self, incoming: Queue) -> bool:
        """Проверяет, что присланная очередь получена небольшой правкой одного из состояний окна.

        Args:
            incoming: Очередь, пришедшая от сервера.

        Returns:
            :obj:`bool`: Относится ли к этому окну присланная очередь.
        """
        if len(incoming.items) == 0:
            return False

        if _find_linked(_get_views(self), incoming) is not None:
            return True

        matches = [_match(view, incoming) for view in _get_distinct(_get_views(self))]

        return any(
            _is_simple(match, incoming) and _count_changes(match) * 4 <= len(incoming.items) for match in matches
        )


@dataclass(frozen=True)
class _Match:
    view: WindowView
    slots: Tuple[Optional[int], ...]
    cut: Tuple[int, ...]
    removed_count: int
    added_count: int
    base_id: str = ''


def make_window(queue: Queue, size: int = WINDOW_SIZE) -> QueueWindow:
    """Выбирает часть очереди вокруг текущего элемента в порядке воспроизведения.

    Args:
        queue: Полная очередь.
        size: Наибольший размер окна.

    Returns:
        :obj:`yandex_music.ynison._core.window.QueueWindow`: Окно.
    """
    total = len(queue.items)
    if total <= size:
        return QueueWindow(queue, tuple(range(total)))

    order = get_play_order(queue)
    position = order.index(queue.current_index) if queue.current_item is not None else 0
    start = min(max(0, position - size // 2), total - size)

    return cut_window(queue, order[start : start + size])


def cut_window(queue: Queue, visible: Sequence[int]) -> QueueWindow:
    """Собирает окно из заданных элементов очереди.

    Args:
        queue: Полная очередь.
        visible: Индексы элементов окна в порядке воспроизведения.

    Returns:
        :obj:`yandex_music.ynison._core.window.QueueWindow`: Окно.
    """
    indices = tuple(sorted(visible))
    window_indices = {index: window_index for window_index, index in enumerate(indices)}
    reached = sum(1 for index in indices if index <= queue.live_index)

    window = replace(
        queue,
        items=tuple(queue.items[index] for index in indices),
        current_index=window_indices.get(queue.current_index, -1),
        live_index=reached - 1,
        shuffle=tuple(window_indices[index] for index in visible) if queue.shuffle is not None else None,
    )

    return QueueWindow(normalize(window), indices, source_items=queue.items)


def edit_window(queue: Queue, window: QueueWindow, size: int = WINDOW_LIMIT) -> Optional[QueueWindow]:
    """Переносит на полученное окно правку, которую сделал пульт.

    Устройство, которое играет, узнаёт своё окно, только если границы не сдвинулись, поэтому пульт
    отправляет те же элементы с добавленными и без удалённых. Если их больше предела, окно
    обрезается вокруг текущего трека, а при перемешивании начинается с него.

    Args:
        queue: Полная очередь после правки.
        window: Окно, которое видит сервер.
        size: Наибольший размер окна.

    Returns:
        :obj:`yandex_music.ynison._core.window.QueueWindow`: Окно или :obj:`None`, если это другая очередь
            или текущего элемента в окне нет.
    """
    source_items = _get_source_items(window)
    known = {id(item) for item in source_items}
    seen = {id(source_items[index]) for index in window.indices}
    order = get_play_order(queue)
    visible = [index for index in order if id(queue.items[index]) in seen or id(queue.items[index]) not in known]

    if queue.current_index not in visible or not any(id(item) in seen for item in queue.items):
        return None

    if len(visible) > size:
        position = visible.index(queue.current_index)
        if queue.shuffle is None:
            start = min(max(0, position - _CENTER_MARGIN), len(visible) - size)
            visible = visible[start : start + size]
        elif position < size:
            visible = visible[position:size]
        else:
            return None

    return cut_window(queue, visible)


def merge_window(queue: Queue, window: QueueWindow, incoming: Queue) -> Tuple[Queue, QueueWindow]:
    """Переносит чужую правку окна на полную очередь.

    Пульт мог прислать правку одного из последних окон или своё окно той же очереди. Элементы,
    которых он не видел или не отправил из-за предела, остаются на своих местах. Если прислана
    другая очередь, она заменяет полную целиком.

    Пульт на этой библиотеке ссылается в версии на состояние, от которого сделал правку. Правки остальных
    приложений сопоставляются с известными состояниями по содержимому.

    Args:
        queue: Полная очередь.
        window: Последнее отправленное окно.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`tuple`: Полная очередь с применённой правкой и окно, которое теперь видит сервер.
    """
    match = _find_match(queue, window, incoming)
    if match is None:
        return incoming, QueueWindow(incoming, tuple(range(len(incoming.items))))

    total = len(queue.items)
    positions = _locate(queue, match.view)
    applied: Dict[int, int] = {}
    if match.base_id != '':
        applied = _find_applied(queue, _get_views(window), match, incoming)
    keys = [
        applied[index] if index in applied else _get_key(positions, slot, total + index)
        for index, slot in enumerate(match.slots)
    ]
    cut = {positions[slot] for slot in match.cut if slot in positions}
    visible = {*positions.values(), *applied.values()} - cut

    merged_keys = _weave(range(total), visible, keys)
    indices = {key: index for index, key in enumerate(merged_keys)}
    added = {key: item for key, item in zip(keys, incoming.items) if key >= total}
    merged_indices = tuple(indices[key] for key in keys)

    merged = normalize(
        replace(
            incoming,
            items=tuple(added[key] if key in added else queue.items[key] for key in merged_keys),
            current_index=merged_indices[incoming.current_index] if incoming.current_item is not None else -1,
            live_index=_merge_live_index(queue, incoming, match, merged_indices, indices),
            shuffle=_merge_order(queue, visible, incoming, keys, indices),
        )
    )
    views = [_make_view(merged, merged_indices, incoming.live_index)]
    if len(cut) > 0:
        remote_indices = sorted({*merged_indices, *(indices[key] for key in cut)})
        remote_live_index = sum(1 for index in remote_indices if index <= merged.live_index) - 1
        views.append(_make_view(merged, remote_indices, remote_live_index))

    author_id = incoming.version.device_id if match.base_id != '' else ''
    views = [
        replace(view, version_id=incoming.version.id, author_id=author_id, base_id=match.base_id) for view in views
    ]

    return merged, QueueWindow(incoming, merged_indices, _join_views(views, _get_views(window)), merged.items)


def _get_views(window: QueueWindow) -> Tuple[WindowView, ...]:
    if len(window.views) > 0:
        return window.views

    queue = window.queue

    return (
        WindowView(
            items=queue.items,
            shuffle=queue.shuffle,
            current_index=queue.current_index,
            live_index=queue.live_index,
            version_id=queue.version.id,
            is_whole=len(queue.items) == len(_get_source_items(window)),
        ),
    )


def _get_source_items(window: QueueWindow) -> Tuple[QueueItem, ...]:
    return window.source_items if len(window.source_items) > 0 else window.queue.items


def _join_views(views: Sequence[WindowView], previous: Sequence[WindowView]) -> Tuple[WindowView, ...]:
    return (*views, *(view for view in previous if view not in views))[:_HISTORY_SIZE]


def _get_distinct(views: Sequence[WindowView]) -> List[WindowView]:
    distinct: Dict[Tuple[object, ...], WindowView] = {}
    for view in views:
        items = tuple(id(item) for item in view.items)
        _ = distinct.setdefault((items, view.shuffle, view.current_index, view.live_index), view)
        if len(distinct) == _GUESS_SIZE:
            break

    return list(distinct.values())


def _make_view(queue: Queue, indices: Sequence[int], live_index: int) -> WindowView:
    slots = {index: slot for slot, index in enumerate(indices)}
    shuffle = tuple(slots[index] for index in queue.shuffle if index in slots) if queue.shuffle is not None else None

    return WindowView(
        items=tuple(queue.items[index] for index in indices),
        shuffle=shuffle,
        current_index=slots.get(queue.current_index, -1),
        live_index=live_index,
        is_whole=len(indices) == len(queue.items),
    )


def _find_match(queue: Queue, window: QueueWindow, incoming: Queue) -> Optional[_Match]:
    """Находит состояние, от которого сделана правка.

    Args:
        queue: Полная очередь.
        window: Последнее отправленное окно.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        Сопоставление с этим состоянием или :obj:`None`, если прислана другая очередь.
    """
    if len(queue.items) == 0 or len(incoming.items) == 0 or _is_other_source(queue.source, incoming.source):
        return None

    views = _get_views(window)
    linked = _find_linked(views, incoming)
    is_whole = len(window.indices) == len(queue.items)
    if linked is not None and not (is_whole and linked.view.is_whole):
        return linked

    if is_whole:
        match = _match(views[0], incoming)

        return match if len(match.cut) > 0 and _is_edit(queue, match, incoming) else None

    match = _choose_match([_match(view, incoming) for view in _get_distinct(views)], incoming)
    is_large = len(incoming.items) * 2 >= len(window.indices)
    is_edit_of_latest = match.view is views[0] and _is_simple(match, incoming)

    if is_large and not is_edit_of_latest and _count_changes(match) > 1:
        exact = next((view for view in _find_slices(queue, incoming) if _is_same_view(view, incoming)), None)
        match = _match(exact, incoming) if exact is not None else match

    if _has_hidden_tracks(queue, match, incoming):
        is_addition = match.removed_count == 0 and _is_simple(match, incoming)
        shifted = min((_match(view, incoming) for view in _find_slices(queue, incoming)), key=_count_changes)
        is_other_window = shifted.added_count == 0 and _is_order_kept(shifted)

        if _count_changes(shifted) * 4 > len(incoming.items):
            shifted = _match(_find_scattered(queue, incoming), incoming)
            is_other_window = _is_reshuffled(match, incoming)

        if _count_changes(shifted) < _count_changes(match) and (is_other_window or not is_addition):
            return shifted if is_large and _is_edit(queue, shifted, incoming) else None

    return match if _is_edit(queue, match, incoming) else None


def _find_linked(views: Sequence[WindowView], incoming: Queue) -> Optional[_Match]:
    """Находит состояние, на которое ссылается версия правки.

    Пока плеер не ответил, все правки пульта ссылаются на одно состояние, но каждая сделана поверх предыдущей.
    Поэтому правка сопоставляется с последним окном, которое пульт отправил от этого состояния, если оно есть.

    Args:
        views: Известные состояния, от новых к старым.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        Сопоставление или :obj:`None`, если ссылки нет или она случайна: общих элементов с состоянием нет.
    """
    base = next((view for view in views if is_linked_version(incoming.version, view.version_id)), None)
    if base is None:
        return None

    author = (incoming.version.device_id, base.version_id)
    latest = next((view for view in views if (view.author_id, view.base_id) == author), base)
    match = _match(latest, incoming)

    return replace(match, base_id=base.version_id) if match.added_count < len(match.slots) else None


def _is_same_view(view: WindowView, incoming: Queue) -> bool:
    match = _match(view, incoming)

    return _count_changes(match) == 0 and _is_order_kept(match)


def _choose_match(matches: Sequence[_Match], incoming: Queue) -> _Match:
    """Выбирает состояние, от которого сделана правка.

    Пульт обычно правит последнее состояние. Более старое подходит, если с последним присланная
    очередь расходится сразу и добавленными, и удалёнными элементами или текущим элементом.

    По самой очереди нельзя отличить отмену последней правки от повтора прежнего состояния. Если она
    совпала со старым состоянием, но объясняется и одной правкой последнего, это считается отменой:
    добавленные последней правкой элементы удаляются, удалённые возвращаются. При повторах треков
    место правки по идентификаторам неоднозначно, поэтому текущий элемент сверяется и по индексу.

    Если выбрано старое состояние или сменился текущий элемент, несколько изменений отвергаются, когда
    присланная очередь точно совпала с отрезком полной: это окно другого устройства. Остаётся неразличимым
    окно другого приложения, которое отличается от старого состояния одним элементом или уже содержит
    правку: тогда элемент может добавиться или удалиться лишний раз. Пульт на этой библиотеке ссылается
    на исходное состояние в версии, и угадывать его не нужно.

    Args:
        matches: Сопоставления с известными состояниями, от новых к старым.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        Самое подходящее сопоставление.
    """
    simple = next((match for match in matches if _is_simple(match, incoming)), None)

    return simple if simple is not None else min(matches, key=_count_changes)


def _is_simple(match: _Match, incoming: Queue) -> bool:
    view = match.view
    index = incoming.current_index
    has_same_place = index == view.current_index >= 0 and incoming.items[index].id == view.items[index].id
    is_same_current = has_same_place or match.slots[index] == view.current_index
    is_single_edit = match.removed_count == 0 or match.added_count == 0

    return _count_changes(match) == 0 or (is_same_current and is_single_edit)


def _is_other_source(source: Optional[Source], incoming: Optional[Source]) -> bool:
    """Проверяет, что источники известны и различаются.

    Пульт может потерять источник при обычной правке: неизвестный ему плейлист он отправляет
    без источника, а волну продолжает в своей сессии.

    Args:
        source: Источник полной очереди.
        incoming: Источник присланной очереди.

    Returns:
        :obj:`bool`: Относится ли присланная очередь к другому источнику.
    """
    if source is None or incoming is None or SourceType.WAVE in (source.type, incoming.type):
        return False
    if source.type is not incoming.type:
        return True

    has_same_format = (':' in source.id) == (':' in incoming.id)

    return source.id != '' and incoming.id != '' and has_same_format and source.id != incoming.id


def _is_same_source(source: Optional[Source], incoming: Optional[Source]) -> bool:
    if source is None or incoming is None:
        return False

    return (source.type, source.id, source.seeds) == (incoming.type, incoming.id, incoming.seeds)


def _is_edit(queue: Queue, match: _Match, incoming: Queue) -> bool:
    """Отличает правку от замены очереди.

    Args:
        queue: Полная очередь.
        match: Сопоставление с состоянием, от которого могла быть сделана правка.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`bool`: Правка ли это.
    """
    shared = len(match.slots) - match.added_count
    if shared * 2 >= max(shared + match.removed_count, len(match.slots)):
        return True
    if shared == 0 or not _is_same_source(queue.source, incoming.source) or not _is_order_kept(match):
        return False

    return match.added_count == 0 or _is_large_insertion(match, incoming)


def _is_order_kept(match: _Match) -> bool:
    known = [slot for slot in match.slots if slot is not None]

    return known == sorted(known)


def _is_reshuffled(match: _Match, incoming: Queue) -> bool:
    """Проверяет, что другое устройство перемешало очередь заново, а не изменило присланный порядок.

    Args:
        match: Сопоставление с состоянием, которое видел пульт.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`bool`: Сохранилось ли на своих местах меньше половины известных элементов.
    """
    if incoming.shuffle is None:
        return False
    if match.view.shuffle is None:
        return True

    received = [match.slots[index] for index in incoming.shuffle]
    known = [slot for slot in received if slot is not None]

    return len(_find_unmoved(match.view.shuffle, set(known), known)) * 2 < len(known)


def _is_large_insertion(match: _Match, incoming: Queue) -> bool:
    if len(match.cut) == 0 or match.removed_count > 0 or match.slots[incoming.current_index] is None:
        return False

    order = get_play_order(incoming)
    added = [place for place, index in enumerate(order) if match.slots[index] is None]
    is_centered = incoming.shuffle is not None or min(match.cut) > 0 or incoming.current_index >= _CENTER_MARGIN

    return is_centered and added[-1] - added[0] + 1 == len(added)


def _count_changes(match: _Match) -> int:
    return match.removed_count + match.added_count


def _has_hidden_tracks(queue: Queue, match: _Match, incoming: Queue) -> bool:
    """Проверяет, что добавленные элементы могут быть скрытыми элементами полной очереди.

    Другое устройство присылает своё окно той же очереди, и соседи нашего окна в нём выглядят добавленными.

    Args:
        queue: Полная очередь.
        match: Сопоставление с состоянием, от которого могла быть сделана правка.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`bool`: Нужно ли искать присланные элементы в полной очереди.
    """
    if match.added_count == 0 or _is_single_insertion(queue, match, incoming):
        return False

    seen = Counter(item.id for item in match.view.items)
    hidden = Counter(item.id for item in queue.items) - seen

    return any(slot is None and item.id in hidden for slot, item in zip(match.slots, incoming.items))


def _is_single_insertion(queue: Queue, match: _Match, incoming: Queue) -> bool:
    """Проверяет, что элементы добавили в одно место целого окна.

    Добавленные в конец элементы могут совпасть со следующими скрытыми, и по самой очереди это не отличить
    от окна другого устройства. Тогда выбирается добавление: повтор трека лучше его потери. Исключение,
    если прислано ровно столько элементов, сколько в наибольшем окне или во всей очереди.

    Args:
        queue: Полная очередь.
        match: Сопоставление с состоянием, от которого могла быть сделана правка.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`bool`: Считать ли правку добавлением.
    """
    is_untouched = match.removed_count + len(match.cut) == 0
    if not is_untouched or not _is_simple(match, incoming) or len(incoming.items) in (WINDOW_LIMIT, len(queue.items)):
        return False

    added = [index for index, slot in enumerate(match.slots) if slot is None]

    return added[-1] - added[0] + 1 == len(added)


def _find_slices(queue: Queue, incoming: Queue) -> List[WindowView]:
    """Находит отрезки полной очереди, которые могли быть окном другого устройства.

    Args:
        queue: Полная очередь.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`list` из :obj:`yandex_music.ynison._core.window_view.WindowView`: Отрезки исходного порядка
            и порядка воспроизведения.
    """
    slices = [_find_slice(queue, range(len(queue.items)), [item.id for item in incoming.items])]
    if queue.shuffle is not None and incoming.shuffle is not None:
        received = [incoming.items[index].id for index in incoming.shuffle]
        slices.append(_find_slice(queue, queue.shuffle, received))

    return [_make_view(queue, sorted(indices), len(queue.items)) for indices in slices]


def _find_scattered(queue: Queue, incoming: Queue) -> WindowView:
    """Собирает присланные элементы по всей очереди: другое устройство перемешало её по-своему.

    Args:
        queue: Полная очередь.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`yandex_music.ynison._core.window_view.WindowView`: Найденные элементы.
    """
    rest = Counter(item.id for item in incoming.items)
    indices: List[int] = []

    for index, item in enumerate(queue.items):
        if rest[item.id] > 0:
            rest[item.id] -= 1
            indices.append(index)

    return _make_view(queue, indices, len(queue.items))


def _find_slice(queue: Queue, order: Sequence[int], received: Sequence[str]) -> Sequence[int]:
    """Находит отрезок порядка, который соответствует присланным элементам.

    Отрезок ищется вокруг самой длинной общей части. Элементы по его краям, которым ничего
    не соответствует, другое устройство не удаляло, а не отправило.

    Args:
        queue: Полная очередь.
        order: Исходный порядок или порядок воспроизведения.
        received: Идентификаторы присланных элементов в том же порядке.

    Returns:
        Индексы элементов отрезка.
    """
    ids = [queue.items[index].id for index in order]
    longest = SequenceMatcher(None, ids, received, autojunk=False).find_longest_match(0, len(ids), 0, len(received))
    start = max(0, longest.a - longest.b - _SEARCH_MARGIN)
    end = longest.a + len(received) - longest.b + _SEARCH_MARGIN

    blocks = SequenceMatcher(None, ids[start:end], received, autojunk=False).get_matching_blocks()
    matched = [block for block in blocks if block.size > 0]
    if len(matched) == 0:
        return ()

    return order[start + matched[0].a : start + matched[-1].a + matched[-1].size]


def _match(view: WindowView, incoming: Queue) -> _Match:
    """Сопоставляет присланные элементы с теми, которые видел пульт.

    Args:
        view: Состояние, от которого могла быть сделана правка.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        Сопоставление.
    """
    slots = _match_items(view, incoming)
    matched = {slot for slot in slots if slot is not None}
    missing = [slot for slot in range(len(view.items)) if slot not in matched]
    cut = _find_cut(view, incoming, slots, missing)

    return _Match(
        view=view,
        slots=tuple(slots),
        cut=tuple(cut),
        removed_count=len(missing) - len(cut),
        added_count=len(slots) - len(matched),
    )


def _match_items(view: WindowView, incoming: Queue) -> List[Optional[int]]:
    seen = [item.id for item in view.items]
    received = [item.id for item in incoming.items]
    places: Dict[str, Deque[int]] = {}
    slots: List[Optional[int]] = [None] * len(received)

    if len(set(seen)) < len(seen) or len(set(received)) < len(received):
        slots = _match_repeated(view, incoming)

    matched = {slot for slot in slots if slot is not None}
    for slot, item_id in enumerate(seen):
        if slot not in matched:
            places.setdefault(item_id, deque()).append(slot)
    for index, item_id in enumerate(received):
        same = places.get(item_id)
        if slots[index] is None and same is not None and len(same) > 0:
            slots[index] = same.popleft()

    return slots


def _match_repeated(view: WindowView, incoming: Queue) -> List[Optional[int]]:
    """Сопоставляет одинаковые треки по месту в порядке, который правка меняет меньше.

    Args:
        view: Состояние, от которого могла быть сделана правка.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        Место в состоянии для каждого присланного элемента или :obj:`None`, если пары не нашлось.
    """
    seen_order: Sequence[int] = range(len(view.items))
    received_order: Sequence[int] = range(len(incoming.items))
    if view.shuffle is not None and incoming.shuffle is not None:
        seen_order = view.shuffle
        received_order = incoming.shuffle

    seen = [view.items[slot].id for slot in seen_order]
    received = [incoming.items[index].id for index in received_order]
    slots: List[Optional[int]] = [None] * len(received)

    for block in SequenceMatcher(None, seen, received, autojunk=False).get_matching_blocks():
        for offset in range(block.size):
            slots[received_order[block.b + offset]] = seen_order[block.a + offset]

    return slots


def _find_cut(
    view: WindowView, incoming: Queue, slots: Sequence[Optional[int]], missing: Sequence[int]
) -> Sequence[int]:
    """Находит элементы, которые пульт не удалял, а не отправил из-за предела.

    Без перемешивания пульт отправляет 200 элементов вокруг текущего. При перемешивании он берёт
    первые 200 элементов порядка воспроизведения и отбрасывает из них уже сыгранные.

    Args:
        view: Состояние, от которого могла быть сделана правка.
        incoming: Очередь, пришедшая от сервера.
        slots: Место в состоянии для каждого присланного элемента.
        missing: Места, которых нет в присланной очереди.

    Returns:
        Места неотправленных элементов.
    """
    if len(missing) in (0, len(view.items)):
        return ()

    order: Sequence[int] = range(len(view.items))
    limit = WINDOW_LIMIT
    if is_linked_version(incoming.version, view.version_id) and has_recommendation(incoming):
        limit -= 1

    if incoming.shuffle is not None:
        current = slots[incoming.current_index]
        if view.shuffle is None or current is None or incoming.shuffle[0] != incoming.current_index:
            return ()
        order = view.shuffle
        limit -= order.index(current)

    if len(incoming.items) != limit:
        return ()

    absent = set(missing)
    first = next((place for place, slot in enumerate(order) if slot not in absent), len(order))
    last = next((place for place in range(len(order) - 1, -1, -1) if order[place] not in absent), -1)
    if incoming.shuffle is not None and order[first] != slots[incoming.current_index]:
        return ()

    return (*order[:first], *order[last + 1 :])


def _locate(queue: Queue, view: WindowView) -> Dict[int, int]:
    """Находит, где элементы состояния стоят в полной очереди.

    Args:
        queue: Полная очередь.
        view: Состояние, которое видел пульт.

    Returns:
        :obj:`dict`: Индекс в полной очереди для каждого места. Удалённых с тех пор элементов нет.
    """
    places: Dict[int, Deque[int]] = {}
    for index, item in enumerate(queue.items):
        places.setdefault(id(item), deque()).append(index)

    positions: Dict[int, int] = {}
    for slot, item in enumerate(view.items):
        same = places.get(id(item))
        if same is not None and len(same) > 0:
            positions[slot] = same.popleft()

    return positions


def _get_key(positions: Dict[int, int], slot: Optional[int], new_key: int) -> int:
    return positions.get(slot, new_key) if slot is not None else new_key


def _find_applied(queue: Queue, views: Sequence[WindowView], match: _Match, incoming: Queue) -> Dict[int, int]:
    """Находит удалённые элементы, которые уже вернула в очередь другая правка пульта.

    Args:
        queue: Полная очередь.
        views: Известные состояния.
        match: Сопоставление с состоянием, от которого сделана правка.
        incoming: Очередь, пришедшая от сервера.

    Returns:
        :obj:`dict`: Индекс в полной очереди для индекса присланного элемента.
    """
    base = match.view
    seen = {id(item) for view in views for item in view.items}
    present = {id(item) for item in queue.items}
    known = {id(item) for item in base.items}
    free: Dict[str, Deque[int]] = {}
    for index, item in enumerate(queue.items):
        if id(item) in seen and id(item) not in known:
            free.setdefault(item.id, deque()).append(index)

    applied: Dict[int, int] = {}
    for index, (slot, item) in enumerate(zip(match.slots, incoming.items)):
        same = free.get(item.id)
        is_removed = slot is not None and id(base.items[slot]) not in present
        if is_removed and same is not None and len(same) > 0:
            applied[index] = same.popleft()

    return applied


def _merge_live_index(
    queue: Queue, incoming: Queue, match: _Match, merged_indices: Sequence[int], indices: Dict[int, int]
) -> int:
    """Находит последний достигнутый элемент волны, в том числе скрытый за концом окна.

    Args:
        queue: Полная очередь до правки.
        incoming: Очередь, пришедшая от сервера.
        match: Сопоставление с состоянием, от которого сделана правка.
        merged_indices: Индексы присланных элементов в полной очереди после правки.
        indices: Индексы ключей в полной очереди после правки.

    Returns:
        :obj:`int`: Индекс в полной очереди после правки.
    """
    if not 0 <= incoming.live_index < len(merged_indices):
        return len(indices)

    live_index = merged_indices[incoming.live_index]
    known = [index for index, slot in enumerate(match.slots) if slot is not None and slot <= match.view.live_index]
    if incoming.live_index < max(known, default=0) or queue.wave is None:
        return live_index

    reached = next((indices[key] for key in range(queue.live_index, -1, -1) if key in indices), -1)

    return max(live_index, reached)


def _weave(order: Sequence[int], base: Set[int], edited: Sequence[int]) -> List[int]:
    """Возвращает скрытые элементы на их места в изменённой последовательности.

    Скрытый элемент следует за ближайшим предыдущим видимым, который правка не сдвинула.

    Args:
        order: Полная последовательность до правки.
        base: Элементы, которые видел автор правки.
        edited: Видимая последовательность после правки.

    Returns:
        :obj:`list` из :obj:`int`: Полная последовательность после правки.
    """
    anchors = _find_unmoved(order, base, edited)
    merged: List[int] = []
    hidden: Dict[int, List[int]] = {}
    following = merged

    for key in order:
        if key in anchors:
            following = hidden.setdefault(key, [])
        elif key not in base:
            following.append(key)

    pending: List[int] = []
    for key in edited:
        if key in anchors:
            merged.extend(pending)
            pending = hidden[key]
        merged.append(key)
    merged.extend(pending)

    return merged


def _find_unmoved(order: Sequence[int], base: Set[int], edited: Sequence[int]) -> Set[int]:
    """Находит самую длинную часть последовательности, сохранившую взаимный порядок.

    Args:
        order: Полная последовательность до правки.
        base: Элементы, которые видел автор правки.
        edited: Видимая последовательность после правки.

    Returns:
        :obj:`set` из :obj:`int`: Элементы, которые правка не сдвинула.
    """
    positions = {key: position for position, key in enumerate(order) if key in base}
    known = [key for key in edited if key in positions]
    lengths: List[int] = []
    tails: List[int] = []

    for key in known:
        length = bisect_left(tails, positions[key])
        tails[length : length + 1] = [positions[key]]
        lengths.append(length)

    unmoved: Set[int] = set()
    expected = len(tails) - 1
    limit = len(order)

    for key, length in zip(reversed(known), reversed(lengths)):
        if length == expected and positions[key] < limit:
            unmoved.add(key)
            expected -= 1
            limit = positions[key]

    return unmoved


def _merge_order(
    queue: Queue, base: Set[int], incoming: Queue, keys: Sequence[int], indices: Dict[int, int]
) -> Optional[Tuple[int, ...]]:
    """Переносит присланный порядок воспроизведения на полную очередь.

    Args:
        queue: Полная очередь до правки.
        base: Индексы элементов, которые видел автор правки.
        incoming: Очередь, пришедшая от сервера.
        keys: Ключи присланных элементов.
        indices: Индексы ключей в полной очереди после правки.

    Returns:
        Порядок воспроизведения или :obj:`None`, если перемешивание выключено.
    """
    if incoming.shuffle is None:
        return None

    edited = [keys[index] for index in incoming.shuffle]
    order = get_play_order(queue)
    known_count = sum(1 for key in edited if key in base)
    is_reshuffled = queue.shuffle is None or len(_find_unmoved(order, base, edited)) * 2 < known_count
    merged = [*edited, *(key for key in order if key not in base)] if is_reshuffled else _weave(order, base, edited)

    return tuple(indices[key] for key in merged)
