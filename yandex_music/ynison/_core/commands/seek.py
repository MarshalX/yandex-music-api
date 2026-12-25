from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import require_item
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import PlaybackState


@dataclass(frozen=True)
class SeekCommand(Command):
    """Перематывает текущий элемент.

    Attributes:
        position_ms (:obj:`int`): Новая позиция в миллисекундах.
    """

    position_ms: int

    is_status_change: ClassVar[bool] = True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        require_item(state)
        position_ms = max(0, self.position_ms)

        if state.status.duration_ms > 0:
            position_ms = min(position_ms, state.status.duration_ms)

        status = replace(state.status, position_ms=position_ms, timestamp_ms=context.now_ms)

        return Transition(replace(state, status=status), ReportKind.STATUS)
