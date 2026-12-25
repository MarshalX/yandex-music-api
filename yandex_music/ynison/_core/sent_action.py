"""Действие, на которое сервер ещё не ответил."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable, Optional, Set

if TYPE_CHECKING:
    from yandex_music.ynison._core.output import SessionOutput


@dataclass
class SentAction:
    """Класс, представляющий отправленное действие.

    Attributes:
        rids (:obj:`set` из :obj:`str`): Идентификаторы запросов без ответа.
        repeat: Повторяет действие.
        is_takeover (:obj:`bool`): Запрашивает ли действие активность для ждущей команды.
        delivered_at_ms (:obj:`int`, optional): Когда действие считается доставленным, если сервер
            на такие запросы не отвечает. :obj:`None`, если ответ обязателен.
        is_cancelled (:obj:`bool`): Отменено ли действие. Оно остаётся в журнале, чтобы отказ на него
            нашёл и отправленные позже действия, но не повторяется.
        is_repeated (:obj:`bool`): Повторено ли действие или сообщено, что его результат неизвестен.
    """

    rids: Set[str]
    repeat: Callable[[], 'SessionOutput']
    is_takeover: bool = False
    delivered_at_ms: Optional[int] = None
    is_cancelled: bool = False
    is_repeated: bool = False
