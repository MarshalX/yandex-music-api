from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core import queue as queue_ops
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.status import require_item, restart_status
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState, Queue


@dataclass(frozen=True)
class PlayQueueCommand(Command):
    """Заменяет очередь и начинает её воспроизведение.

    Attributes:
        queue (:obj:`yandex_music.ynison.playback.Queue`): Новая очередь.
        position_ms (:obj:`int`): Начальная позиция в миллисекундах.
        paused (:obj:`bool`): Начать ли на паузе.
        shuffle (:obj:`bool`): Перемешать ли очередь.
    """

    queue: Queue
    position_ms: int = 0
    paused: bool = False
    shuffle: bool = False

    capability: ClassVar[Capability] = Capability.PLAY_QUEUE

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        queue = queue_ops.normalize(replace(self.queue, generation=state.queue.generation + 1))

        if self.shuffle:
            queue = queue_ops.set_shuffle(queue, enabled=True, rng=context.rng)

        next_state = replace(state, queue=queue)
        require_item(next_state)
        status = restart_status(state, queue, context.now_ms, paused=self.paused)

        return Transition(
            replace(next_state, status=replace(status, position_ms=max(0, self.position_ms), speed=1.0)),
            ReportKind.STATE,
            is_reload=True,
        )
