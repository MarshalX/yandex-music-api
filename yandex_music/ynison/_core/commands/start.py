from dataclasses import dataclass, field
from typing import ClassVar

from typing_extensions import override

from yandex_music.exceptions import YnisonUnsupportedError
from yandex_music.ynison._core.commands.command import Command
from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState, Source, StartOptions


@dataclass(frozen=True)
class StartCommand(Command):
    """Запускает источник, треки которого находит активное устройство.

    Attributes:
        source (:obj:`yandex_music.ynison.playback.Source`): Источник.
        options (:obj:`yandex_music.ynison.playback.StartOptions`): Настройки запуска.
    """

    source: Source
    options: StartOptions = field(default_factory=StartOptions)

    capability: ClassVar[Capability] = Capability.START_SOURCE

    @override
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        raise YnisonUnsupportedError('Для запуска источника нужен queue_provider')
