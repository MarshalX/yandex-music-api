"""Что показывали отправленные версии очереди и где эти элементы стоят сейчас."""

from collections import deque
from typing import Deque, Dict, List, Optional, Sequence, Tuple

from yandex_music.ynison.playback import QueueItem

_HISTORY_SIZE = 64

Places = Tuple[Optional[int], ...]
"""Нынешние индексы элементов окна в полной очереди. :obj:`None`, если элемента больше нет."""


class WindowHistory:
    """Помнит окна последних версий, чтобы выполнить команду, отправленную до смены очереди.

    Хранятся не элементы, а их нынешние индексы: после каждой правки они сдвигаются вместе с очередью.
    Поэтому одинаковые треки не путаются, а память не зависит от длины очереди.
    """

    def __init__(self) -> None:
        self._items: Tuple[QueueItem, ...] = ()
        self._windows: Deque[Tuple[str, Places]] = deque(maxlen=_HISTORY_SIZE)

    @property
    def items(self) -> Tuple[QueueItem, ...]:
        """Элементы полной очереди, на которые указывают индексы."""
        return self._items

    def clear(self) -> None:
        """Забывает окна: старые индексы не относятся к новой очереди."""
        self._items = ()
        self._windows.clear()

    def follow(self, items: Tuple[QueueItem, ...], is_same: bool) -> None:
        """Сдвигает индексы вслед за правкой очереди.

        Args:
            items: Элементы полной очереди после правки.
            is_same: Совпадают ли треки на всех местах. Тогда элемент, объект которого создан заново,
                остаётся на своём месте.
        """
        previous = self._items
        self._items = items
        if previous is items or len(self._windows) == 0:
            return

        places = _find_places(previous, items, is_same)
        if all(place is None for place in places):
            self._windows.clear()

            return

        moved: Dict[int, Places] = {}
        for _, window in self._windows:
            if id(window) not in moved:
                moved[id(window)] = tuple(places[place] if place is not None else None for place in window)
        self._windows = deque(
            ((revision, moved[id(window)]) for revision, window in self._windows), maxlen=_HISTORY_SIZE
        )

    def add(self, revision: str, indices: Sequence[int]) -> None:
        """Запоминает окно новой версии.

        Args:
            revision: Идентификатор версии.
            indices: Индексы элементов окна в полной очереди.
        """
        window: Places = tuple(indices)
        if len(self._windows) > 0 and self._windows[-1][1] == window:
            window = self._windows[-1][1]

        self._windows.append((revision, window))

    def find(self, revision: str) -> Optional[Places]:
        """Находит окно версии.

        Args:
            revision: Идентификатор версии.

        Returns:
            Нынешние индексы элементов окна или :obj:`None`, если версия неизвестна.
        """
        return next((window for known, window in reversed(self._windows) if known == revision), None)


def _find_places(previous: Sequence[QueueItem], items: Sequence[QueueItem], is_same: bool) -> List[Optional[int]]:
    """Находит новые индексы элементов.

    Начало и конец, которых правка не коснулась, сопоставляются по порядку. Так один и тот же объект,
    добавленный в очередь дважды, не путается со своей копией.

    Args:
        previous: Элементы до правки.
        items: Элементы после правки.
        is_same: Совпадают ли треки на всех местах.

    Returns:
        :obj:`list`: Новый индекс каждого прежнего элемента или :obj:`None`, если его больше нет.
    """
    limit = min(len(previous), len(items))
    start = next((index for index in range(limit) if previous[index] is not items[index]), limit)
    tail = next(
        (offset for offset in range(limit - start) if previous[-1 - offset] is not items[-1 - offset]), limit - start
    )

    free: Dict[int, Deque[int]] = {}
    for index in range(start, len(items) - tail):
        free.setdefault(id(items[index]), deque()).append(index)

    middle: List[Optional[int]] = []
    for index in range(start, len(previous) - tail):
        same = free.get(id(previous[index]))
        if same is not None and len(same) > 0:
            middle.append(same.popleft())
        else:
            middle.append(index if is_same else None)

    return [*range(start), *middle, *range(len(items) - tail, len(items))]
