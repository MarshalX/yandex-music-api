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
class SetShuffleCommand(Command):
    """Включает или выключает перемешивание.

    Attributes:
        enabled (:obj:`bool`): Включить ли перемешивание.
    """

    enabled: bool

    capability: ClassVar[Capability] = Capability.SHUFFLE

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        queue = queue_ops.set_shuffle(state.queue, self.enabled, context.rng)

        return Transition(replace(state, queue=queue), ReportKind.OPTIONS)
