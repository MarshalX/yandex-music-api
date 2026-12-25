from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import freeze_status, require_item, restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import PlaybackState


@dataclass(frozen=True)
class PlayCommand(Command):
    """Продолжает воспроизведение. Доигравший трек начинается заново."""

    is_status_change: ClassVar[bool] = True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        require_item(state)
        status = freeze_status(state.status, context.now_ms)
        is_finished = status.paused and status.duration_ms > 0 and status.position_ms >= status.duration_ms

        if is_finished:
            status = restart_status(state, state.queue, context.now_ms)

        return Transition(
            replace(state, status=replace(status, paused=False)),
            ReportKind.STATUS,
            is_reload=is_finished,
        )
