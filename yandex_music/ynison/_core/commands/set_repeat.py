from dataclasses import dataclass, replace
from typing import ClassVar

from typing_extensions import override

from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState, RepeatMode


@dataclass(frozen=True)
class SetRepeatCommand(Command):
    """Меняет режим повтора.

    Attributes:
        repeat_mode (:obj:`yandex_music.ynison.playback.RepeatMode`): Новый режим.
    """

    repeat_mode: RepeatMode

    capability: ClassVar[Capability] = Capability.REPEAT

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        queue = replace(state.queue, repeat_mode=self.repeat_mode)

        return Transition(replace(state, queue=queue), ReportKind.OPTIONS)
