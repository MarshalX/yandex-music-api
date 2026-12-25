"""Перевод индексов команд между окном, которое видит другое устройство, и полной очередью."""

from bisect import bisect_left
from dataclasses import replace
from typing import Dict, Optional, Sequence

from yandex_music.exceptions import YnisonConflictError, YnisonQueueBoundaryError
from yandex_music.ynison._core.commands import (
    AddTracksCommand,
    Command,
    MoveItemCommand,
    PlayIndexCommand,
    RemoveItemsCommand,
)


def expand_command(command: Command, places: Sequence[Optional[int]]) -> Optional[Command]:
    """Переводит индексы команды пульта из окна, которое он видел, в нынешнюю полную очередь.

    Скрытые элементы остаются на местах: вставленный или перемещённый элемент встаёт сразу после того,
    за которым его видел пульт, а поставленный первым встаёт перед первым элементом окна. Если предыдущего
    элемента больше нет, местом служит следующий.

    Args:
        command: Команда пульта.
        places: Нынешние индексы элементов окна в полной очереди. :obj:`None` вместо удалённых.

    Returns:
        :obj:`yandex_music.ynison._core.commands.Command`: Команда для полной очереди или :obj:`None`,
            если все элементы, которые нужно удалить, уже удалены.

    Raises:
        :class:`yandex_music.exceptions.YnisonConflictError`: Если индекс вне окна или элемента больше нет.
    """
    if isinstance(command, PlayIndexCommand):
        return replace(command, index=_expand_item(command.index, places))
    if isinstance(command, RemoveItemsCommand):
        found = [_find_item(index, places) for index in command.indices]
        indices = tuple(index for index in found if index is not None)

        return replace(command, indices=indices) if len(indices) > 0 or len(found) == 0 else None
    if isinstance(command, AddTracksCommand):
        return replace(command, at=_expand_place(command.at, places))
    if isinstance(command, MoveItemCommand):
        return _expand_move(command, places)

    return command


def narrow_command(command: Command, indices: Sequence[int], size: int) -> Command:
    """Переводит индексы собственной команды из полной очереди в окно активного устройства.

    Args:
        command: Команда для полной очереди.
        indices: Индексы элементов окна в полной очереди по возрастанию.
        size: Размер полной очереди.

    Returns:
        :obj:`yandex_music.ynison._core.commands.Command`: Команда для окна.

    Raises:
        :class:`yandex_music.exceptions.YnisonQueueBoundaryError`: Если активное устройство не видит этого места.
    """
    if len(indices) == size:
        return command

    slots = {index: slot for slot, index in enumerate(indices)}
    if isinstance(command, PlayIndexCommand):
        return replace(command, index=_narrow_item(command.index, slots))
    if isinstance(command, RemoveItemsCommand):
        return replace(command, indices=tuple(_narrow_item(index, slots) for index in command.indices))
    if isinstance(command, AddTracksCommand):
        return replace(command, at=_narrow_place(command.at, indices, size))
    if isinstance(command, MoveItemCommand):
        return _narrow_move(command, indices, slots)

    return command


def _find_item(index: int, places: Sequence[Optional[int]]) -> Optional[int]:
    if not 0 <= index < len(places):
        raise YnisonConflictError(f'Индекс {index} вне отправленной части очереди из {len(places)} элементов')

    return places[index]


def _expand_item(index: int, places: Sequence[Optional[int]]) -> int:
    place = _find_item(index, places)
    if place is None:
        raise YnisonConflictError(f'Элемента с индексом {index} в очереди больше нет')

    return place


def _expand_place(place: Optional[int], places: Sequence[Optional[int]]) -> Optional[int]:
    if place is None or (place == 0 and len(places) == 0):
        return place
    if not 0 <= place <= len(places):
        raise YnisonConflictError(f'Место {place} вне отправленной части очереди из {len(places)} элементов')

    return _find_gap(place, places)


def _find_gap(place: int, places: Sequence[Optional[int]]) -> int:
    before = places[place - 1] if place > 0 else None
    after = places[place] if place < len(places) else None
    if before is not None:
        return before + 1
    if after is not None:
        return after

    raise YnisonConflictError(f'Соседних элементов места {place} в очереди больше нет')


def _expand_move(command: MoveItemCommand, places: Sequence[Optional[int]]) -> MoveItemCommand:
    from_index = _expand_item(command.from_index, places)
    _ = _find_item(command.to_index, places)
    if command.from_index == command.to_index:
        return replace(command, from_index=from_index, to_index=from_index)

    others = [
        place if place is None or place < from_index else place - 1
        for slot, place in enumerate(places)
        if slot != command.from_index
    ]

    return replace(command, from_index=from_index, to_index=_find_gap(command.to_index, others))


def _narrow_item(index: int, slots: Dict[int, int]) -> int:
    if index not in slots:
        raise YnisonQueueBoundaryError(f'Активное устройство не видит элемент {index}: он вне отправленной им части')

    return slots[index]


def _narrow_place(place: Optional[int], indices: Sequence[int], size: int) -> Optional[int]:
    if place is None or place == size:
        return None
    if len(indices) == 0 or not indices[0] <= place <= indices[-1] + 1:
        raise YnisonQueueBoundaryError(f'Активное устройство не видит место {place}: оно вне отправленной им части')

    return bisect_left(indices, place)


def _narrow_move(command: MoveItemCommand, indices: Sequence[int], slots: Dict[int, int]) -> MoveItemCommand:
    from_index = _narrow_item(command.from_index, slots)
    if not indices[0] <= command.to_index <= indices[-1]:
        raise YnisonQueueBoundaryError(
            f'Активное устройство не видит место {command.to_index}: оно вне отправленной им части'
        )

    others = [index if index < command.from_index else index - 1 for index in indices if index != command.from_index]

    return replace(command, from_index=from_index, to_index=bisect_left(others, command.to_index))
