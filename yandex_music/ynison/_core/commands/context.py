import random
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class CommandContext:
    """Класс, представляющий окружение, в котором выполняется команда.

    Attributes:
        now_ms (:obj:`int`): Текущее unix-время в миллисекундах.
        previous_threshold_ms (:obj:`int`): Позиция, после которой необязательный переход назад
            перематывает трек в начало.
        rng (:obj:`random.Random`): Источник случайности для перемешивания.
        new_id (:obj:`Callable`): Генератор уникальных идентификаторов.
    """

    now_ms: int
    previous_threshold_ms: int
    rng: random.Random
    new_id: Callable[[], str]
