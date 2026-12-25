from dataclasses import dataclass, replace
from typing import ClassVar, Tuple

from typing_extensions import override

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState


@dataclass(frozen=True)
class RemoveItemsCommand(Command):
    """Удаляет элементы из очереди за одну правку.

    Attributes:
        indices (:obj:`tuple` из :obj:`int`): Индексы в исходном порядке до правки.
    """

    indices: Tuple[int, ...]

    capability: ClassVar[Capability] = Capability.EDIT_QUEUE

    @property
    @override
    def uses_index(self) -> bool:
        """Ссылается ли команда на элементы очереди по индексу."""
        return True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        queue = queue_ops.remove(state.queue, self.indices)
        is_reload = state.queue.current_index in self.indices
        paused = True if queue.current_item is None else None
        status = restart_status(state, queue, context.now_ms, paused) if is_reload else state.status

        return Transition(replace(state, queue=queue, status=status), ReportKind.STATE, is_reload=is_reload)
