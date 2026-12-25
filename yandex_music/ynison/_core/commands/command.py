import abc
from typing import ClassVar

from yandex_music.ynison._core.commands.context import CommandContext
from yandex_music.ynison._core.commands.transition import Transition
from yandex_music.ynison.playback import Capability, PlaybackState


class Command(abc.ABC):
    """Команда управления воспроизведением.

    Одинаково описывает команду пульта, плеера и команду, пришедшую с другого устройства.

    Attributes:
        capability (:obj:`yandex_music.ynison.playback.Capability`): Что должен уметь протокол.
        is_status_change (:obj:`bool`): Меняет ли команда только статус воспроизведения.
    """

    capability: ClassVar[Capability] = Capability.PLAYBACK
    is_status_change: ClassVar[bool] = False

    @property
    def uses_index(self) -> bool:
        """Ссылается ли команда на элементы очереди по индексу."""
        return False

    @abc.abstractmethod
    def apply(self, state: PlaybackState, context: CommandContext) -> Transition:
        """Вычисляет состояние после команды.

        Args:
            state: Состояние до команды.
            context: Окружение команды.

        Returns:
            :obj:`yandex_music.ynison._core.commands.Transition`: Результат команды.

        Raises:
            :class:`yandex_music.exceptions.YnisonError`: Если команду нельзя выполнить.
        """
