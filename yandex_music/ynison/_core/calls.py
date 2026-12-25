"""Вызовы приложения: методы плеера и слушатели событий."""

import enum
from collections import deque
from dataclasses import dataclass
from typing import Callable, Deque, FrozenSet, Optional

from yandex_music.ynison.playback import QueueItem


class CallKind(enum.Enum):
    """Вид вызова приложения.

    Attributes:
        EVENT: Слушатель события.
        LOAD: Загрузка элемента очереди.
        PLAY: Продолжение воспроизведения.
        PAUSE: Пауза.
        SEEK: Перемотка.
        STOP: Остановка звука.
        VOLUME: Громкость.
        SPEED: Скорость воспроизведения.
    """

    EVENT = 'event'
    LOAD = 'load'
    PLAY = 'play'
    PAUSE = 'pause'
    SEEK = 'seek'
    STOP = 'stop'
    VOLUME = 'volume'
    SPEED = 'speed'


_SOUND_KINDS = frozenset({CallKind.LOAD, CallKind.PLAY, CallKind.PAUSE, CallKind.SEEK, CallKind.STOP})
_NOTHING: FrozenSet[CallKind] = frozenset()
_SUPERSEDED_KINDS = {
    CallKind.EVENT: _NOTHING,
    CallKind.LOAD: _SOUND_KINDS,
    CallKind.STOP: _SOUND_KINDS,
    CallKind.PLAY: frozenset({CallKind.PLAY, CallKind.PAUSE}),
    CallKind.PAUSE: frozenset({CallKind.PLAY, CallKind.PAUSE}),
    CallKind.SEEK: frozenset({CallKind.SEEK}),
    CallKind.VOLUME: frozenset({CallKind.VOLUME}),
    CallKind.SPEED: frozenset({CallKind.SPEED}),
}


@dataclass(frozen=True, eq=False)
class Call:
    """Класс, представляющий отложенный вызов приложения.

    Attributes:
        kind (:obj:`yandex_music.ynison._core.calls.CallKind`): Вид вызова.
        invoke (:obj:`Callable`): Функция без аргументов. Может вернуть awaitable.
        item (:obj:`yandex_music.ynison.playback.QueueItem`, optional): Загружаемый элемент очереди.
    """

    kind: CallKind
    invoke: Callable[[], object]
    item: Optional[QueueItem] = None


class CallQueue:
    """Очередь вызовов, из которой новые команды вытесняют устаревшие."""

    def __init__(self) -> None:
        self._calls: Deque[Call] = deque()

    def push(self, call: Call) -> None:
        """Добавляет вызов и убирает ещё не начатые вызовы, которые он отменяет.

        Args:
            call: Новый вызов.
        """
        superseded: FrozenSet[CallKind] = _SUPERSEDED_KINDS[call.kind]

        if any(item.kind in superseded for item in self._calls):
            self._calls = deque(item for item in self._calls if item.kind not in superseded)

        self._calls.append(call)

    def pop(self) -> Optional[Call]:
        """Возвращает следующий вызов.

        Returns:
            :obj:`yandex_music.ynison._core.calls.Call` | :obj:`None`: Вызов или :obj:`None`, если очередь пуста.
        """
        return self._calls.popleft() if len(self._calls) > 0 else None
