import math
from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import freeze_status, require_item
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState


def is_valid_speed(speed: float) -> bool:
    """Проверяет, что с такой скоростью можно играть.

    Args:
        speed: Скорость.

    Returns:
        :obj:`bool`: Конечное ли это число больше нуля.
    """
    return math.isfinite(speed) and speed > 0


@dataclass(frozen=True)
class SetSpeedCommand(Command):
    """Меняет скорость воспроизведения.

    Attributes:
        speed (:obj:`float`): Скорость больше нуля, где `1.0` это обычная.
    """

    speed: float

    capability: ClassVar[Capability] = Capability.PLAYBACK_SPEED
    is_status_change: ClassVar[bool] = True

    def __post_init__(self) -> None:
        if not is_valid_speed(self.speed):
            raise ValueError(f'Скорость должна быть конечным числом больше нуля, получено {self.speed}')

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        require_item(state)
        status = replace(freeze_status(state.status, context.now_ms), speed=self.speed)

        return Transition(replace(state, status=status), ReportKind.STATUS)
