from dataclasses import dataclass, field
from typing import Optional, Tuple

from yandex_music.ynison.playback import RepeatMode, StateVersion


@dataclass(frozen=True)
class PlayerOptions:
    """Класс, представляющий настройки очереди, пришедшие отдельно от неё.

    Attributes:
        repeat_mode (:obj:`yandex_music.ynison.playback.RepeatMode`): Режим повтора.
        shuffle (:obj:`tuple` из :obj:`int`, optional): Порядок воспроизведения.
        version (:obj:`yandex_music.ynison.playback.StateVersion`): Версия изменения.
    """

    repeat_mode: RepeatMode = RepeatMode.NONE
    shuffle: Optional[Tuple[int, ...]] = None
    version: StateVersion = field(default_factory=StateVersion)
