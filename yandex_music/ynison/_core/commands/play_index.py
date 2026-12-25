from dataclasses import dataclass, replace

from typing_extensions import override

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import PlaybackState


@dataclass(frozen=True)
class PlayIndexCommand(Command):
    """Запускает элемент очереди по индексу.

    Attributes:
        index (:obj:`int`): Индекс в исходном порядке.
    """

    index: int

    @property
    @override
    def uses_index(self) -> bool:
        """Ссылается ли команда на элементы очереди по индексу."""
        return True

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        queue = queue_ops.select(state.queue, self.index)

        return Transition(
            replace(state, queue=queue, status=restart_status(state, queue, context.now_ms, paused=False)),
            ReportKind.STATE,
            is_reload=True,
        )
