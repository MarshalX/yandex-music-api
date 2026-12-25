from dataclasses import dataclass


@dataclass(frozen=True)
class PlayerSettings:
    """Класс, представляющий настройки поведения плеера.

    Attributes:
        previous_threshold_ms (:obj:`int`): Позиция, после которой необязательный переход назад
            перематывает трек в начало.
        max_consecutive_errors (:obj:`int`): Сколько треков подряд можно пропустить из-за ошибок,
            прежде чем воспроизведение остановится.
        mute_events_if_passive (:obj:`bool`): Не получать события, пока устройство не активно.
            Состояние и список устройств в это время не обновляются.
    """

    previous_threshold_ms: int = 3500
    max_consecutive_errors: int = 5
    mute_events_if_passive: bool = False
