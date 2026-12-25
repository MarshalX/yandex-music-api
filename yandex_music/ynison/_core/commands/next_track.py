from dataclasses import dataclass, replace

from typing_extensions import override

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import require_item, restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import PlaybackState, RepeatMode


@dataclass(frozen=True)
class NextTrackCommand(Command):
    """Переходит к следующему элементу с учётом повтора, перемешивания и рекомендаций волны.

    Attributes:
        is_natural (:obj:`bool`): Доиграл ли текущий элемент сам. Только тогда действует повтор одного трека.
    """

    is_natural: bool = False

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        require_item(state)
        queue = state.queue
        paused = False if self.is_natural else None

        if self.is_natural and queue.repeat_mode is RepeatMode.ONE:
            return Transition(
                replace(state, status=restart_status(state, queue, context.now_ms, paused)),
                ReportKind.STATE,
                is_reload=True,
            )

        index = queue_ops.find_neighbour(queue, 1, wrap=queue.repeat_mode is RepeatMode.ALL)
        queue = queue_ops.select(queue, index) if index is not None else queue_ops.take_recommendation(queue)

        return Transition(
            replace(state, queue=queue, status=restart_status(state, queue, context.now_ms, paused)),
            ReportKind.STATE,
            is_reload=True,
        )
