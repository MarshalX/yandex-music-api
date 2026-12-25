from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Callable, List, Optional

from yandex_music.ynison._core.calls import Call
from yandex_music.ynison._core.commands import StartCommand
from yandex_music.ynison._core.sent_action import SentAction
from yandex_music.ynison._protocol.base import Payload
from yandex_music.ynison.playback import Queue

if TYPE_CHECKING:
    from yandex_music.ynison._core.goal import Goal


@dataclass
class SessionOutput:
    """Класс, представляющий действия, которые оболочка выполняет после перехода сессии.

    Attributes:
        payloads (:obj:`list`): Сообщения серверу в порядке отправки.
        calls (:obj:`list` из :obj:`yandex_music.ynison._core.calls.Call`): Вызовы приложения.
        build (:obj:`yandex_music.ynison._core.commands.StartCommand`, optional): Источник,
            из которого нужно собрать очередь.
        extend (:obj:`yandex_music.ynison.playback.Queue`, optional): Очередь, для которой нужны рекомендации.
        extend_delay_sec (:obj:`int`): Через сколько секунд запросить рекомендации.
        action (:obj:`yandex_music.ynison._core.sent_action.SentAction`, optional): Запись о действии в журнале.
        goal (:obj:`yandex_music.ynison._core.goal.Goal`, optional): Желание, запрос которого есть среди сообщений.
        undo: Возвращает состояние до перехода, если отправить сообщения не удалось.
    """

    payloads: List[Payload] = field(default_factory=list)
    calls: List[Call] = field(default_factory=list)
    build: Optional[StartCommand] = None
    extend: Optional[Queue] = None
    extend_delay_sec: int = 0
    action: Optional[SentAction] = None
    goal: 'Optional[Goal]' = None
    undo: Optional[Callable[[], None]] = None

    def append(self, other: 'SessionOutput') -> None:
        """Добавляет действия следующего перехода.

        Args:
            other: Действия, которые выполняются после уже собранных.
        """
        self.payloads.extend(other.payloads)
        self.calls.extend(other.calls)
        self.build = other.build if other.build is not None else self.build

        if other.extend is not None:
            self.extend = other.extend
            self.extend_delay_sec = other.extend_delay_sec
