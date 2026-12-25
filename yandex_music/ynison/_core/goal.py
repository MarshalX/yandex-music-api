"""Желаемый исход запросов активности."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from yandex_music.ynison._core.commands import PlayQueueCommand
from yandex_music.ynison._core.sent_action import SentAction


class GoalKind(str, Enum):
    """Перечисление желаемых исходов."""

    TAKE = 'take'
    RELEASE = 'release'


@dataclass
class Goal:
    """Класс, представляющий последнее желание пользователя, которое сервер ещё не подтвердил.

    Attributes:
        kind (:obj:`yandex_music.ynison._core.goal.GoalKind`): Стать активным устройством или отдать активность.
        rid (:obj:`str`): Идентификатор последнего запроса. Пустая строка, если после подключения
            он ещё не отправлен.
        until_ms (:obj:`int`): До какого времени ждать ответа.
        command (:obj:`yandex_music.ynison._core.commands.PlayQueueCommand`, optional): Очередь, которую
            нужно запустить, когда устройство станет активным.
        action (:obj:`yandex_music.ynison._core.sent_action.SentAction`, optional): Запись об этом запросе в журнале.
        is_repeated (:obj:`bool`): Повторено ли желание после переподключения.
        has_seen_device (:obj:`bool`): Сообщал ли сервер об активном устройстве, пока ответа не было.
        seen_device_id (:obj:`str`, optional): Последнее такое устройство. Становится активным,
            если ответа так и не будет. :obj:`None`, если активного устройства нет.
    """

    kind: GoalKind
    rid: str
    until_ms: int
    command: Optional[PlayQueueCommand] = None
    action: Optional[SentAction] = None
    is_repeated: bool = False
    has_seen_device: bool = False
    seen_device_id: Optional[str] = None
