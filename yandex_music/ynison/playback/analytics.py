from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Analytics:
    """Класс, представляющий метки для отчётов о прослушивании.

    Attributes:
        from_ (:obj:`str`): Место запуска, поле `from` отчёта.
        navigation_id (:obj:`str`, optional): Идентификатор навигации пользователя.
        playback_action_id (:obj:`str`, optional): Идентификатор действия, запустившего воспроизведение.
    """

    from_: str = ''
    navigation_id: Optional[str] = None
    playback_action_id: Optional[str] = None
