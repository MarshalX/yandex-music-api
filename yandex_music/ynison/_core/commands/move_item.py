from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState


@dataclass(frozen=True)
class MoveItemCommand(Command):
    """Перемещает элемент очереди.

    Attributes:
        from_index (:obj:`int`): Индекс элемента в исходном порядке до правки.
        to_index (:obj:`int`): Индекс этого же элемента после правки.
    """

    from_index: int
    to_index: int

    capability: ClassVar[Capability] = Capability.EDIT_QUEUE

    @property
    @override
    def uses_index(self) -> bool:
        """Ссылается ли команда на элементы очереди по индексу."""
        return True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        queue = queue_ops.move(state.queue, self.from_index, self.to_index)

        return Transition(replace(state, queue=queue), ReportKind.STATE)
