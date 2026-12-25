from dataclasses import dataclass, replace

from typing_extensions import override

from yandex_music.exceptions import YnisonQueueBoundaryError
from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.seek import SeekCommand
from yandex_music.ynison._core.commands.status import require_item, restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import PlaybackState, RepeatMode


@dataclass(frozen=True)
class PreviousTrackCommand(Command):
    """Переходит к предыдущему элементу.

    Attributes:
        force (:obj:`bool`): Переходить всегда. Иначе трек, который играет дольше порога,
            и первый трек очереди перематываются в начало.
    """

    force: bool = True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        require_item(state)
        queue = state.queue
        index = queue_ops.find_neighbour(queue, -1, wrap=queue.repeat_mode is RepeatMode.ALL)
        position_ms = state.status.get_position_ms(context.now_ms)

        if not self.force and (index is None or position_ms > context.previous_threshold_ms):
            return SeekCommand(0).apply(state, context)

        if index is None:
            raise YnisonQueueBoundaryError('В очереди нет предыдущего трека')

        queue = queue_ops.select(queue, index)

        return Transition(
            replace(state, queue=queue, status=restart_status(state, queue, context.now_ms)),
            ReportKind.STATE,
            is_reload=True,
        )
