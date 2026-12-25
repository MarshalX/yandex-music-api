from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import freeze_status, require_item
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import PlaybackState


@dataclass(frozen=True)
class PauseCommand(Command):
    """Ставит воспроизведение на паузу."""

    is_status_change: ClassVar[bool] = True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        require_item(state)
        status = replace(freeze_status(state.status, context.now_ms), paused=True)

        return Transition(replace(state, status=status), ReportKind.STATUS)
