"""Журнал действий, на которые сервер ещё не ответил."""

import logging
from collections import OrderedDict
from typing import TYPE_CHECKING, Dict, List, Optional

from yandex_music.ynison._core.sent_action import SentAction

if TYPE_CHECKING:
    from typing import OrderedDict as OrderedDictType

logger = logging.getLogger('yandex_music.ynison')

MAX_SENT_ACTIONS = 256


class SentActions:
    """Хранит действия в порядке отправки.

    Сервер обрабатывает запросы по очереди, поэтому ответ на запрос подтверждает и все предыдущие.
    Самые старые действия сверх :data:`MAX_SENT_ACTIONS` считаются доставленными.
    """

    def __init__(self) -> None:
        """Создаёт пустой журнал."""
        self._actions: OrderedDictType[int, SentAction] = OrderedDict()
        self._numbers: Dict[str, int] = {}
        self._next_number = 0

    def add(self, action: SentAction) -> None:
        """Добавляет отправленное действие.

        Args:
            action: Действие.
        """
        self._actions[self._next_number] = action
        self._numbers.update(dict.fromkeys(action.rids, self._next_number))
        self._next_number += 1

        if len(self._actions) > MAX_SENT_ACTIONS:
            logger.debug('Ynison: сервер долго не отвечает, самое старое действие считается доставленным')
            self._remove_first()

    def confirm(self, rid: str) -> None:
        """Отмечает ответ сервера.

        Args:
            rid: Идентификатор запроса из ответа.
        """
        number = self._numbers.pop(rid, None)
        if number is None:
            return

        while next(iter(self._actions)) < number:
            self._remove_first()

        rids = self._actions[number].rids
        rids.discard(rid)
        if len(rids) == 0:
            self._remove_first()

    def find(self, rid: str) -> Optional[List[SentAction]]:
        """Находит действие и все отправленные после него.

        Args:
            rid: Идентификатор одного из запросов действия.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._core.sent_action.SentAction`: Действия
                или :obj:`None`, если запрос неизвестен.
        """
        first = self._numbers.get(rid)

        return [action for number, action in self._actions.items() if number >= first] if first is not None else None

    def get_unanswered(self, now_ms: int) -> List[SentAction]:
        """Возвращает действия, результат которых неизвестен.

        Args:
            now_ms: Текущее unix-время в миллисекундах.

        Returns:
            :obj:`list` из :obj:`yandex_music.ynison._core.sent_action.SentAction`: Действия без ответа.
        """
        return [
            action
            for action in self._actions.values()
            if not action.is_cancelled and (action.delivered_at_ms is None or now_ms < action.delivered_at_ms)
        ]

    def clear(self) -> None:
        """Забывает все действия."""
        self._actions.clear()
        self._numbers.clear()

    def _remove_first(self) -> None:
        _, action = self._actions.popitem(last=False)
        for rid in action.rids:
            _ = self._numbers.pop(rid, None)
