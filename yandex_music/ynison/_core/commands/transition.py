from dataclasses import dataclass

from yandex_music.ynison._core.commands.report_kind import ReportKind
from yandex_music.ynison.playback import PlaybackState


@dataclass(frozen=True)
class Transition:
    """Класс, представляющий результат команды.

    Attributes:
        state (:obj:`yandex_music.ynison.playback.PlaybackState`): Состояние после команды.
        report (:obj:`yandex_music.ynison._core.commands.ReportKind`): Изменённая часть состояния.
        is_reload (:obj:`bool`): Нужно ли загрузить текущий элемент заново.
    """

    state: PlaybackState
    report: ReportKind
    is_reload: bool = False
