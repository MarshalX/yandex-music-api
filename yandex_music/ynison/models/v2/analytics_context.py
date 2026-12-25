"""Модель AnalyticsContext."""

from dataclasses import dataclass, field
from typing import Optional

from yandex_music.ynison.models.v2._codec import STRING, wire
from yandex_music.ynison.models.v2.message import YnisonV2Message


@dataclass
class AnalyticsContext(YnisonV2Message):
    """Аналитический контекст воспроизведения.

    Attributes:
        from_ (:obj:`str`): Место запуска, передаётся в отчёте о прослушивании.
        navigation_id (:obj:`str`, optional):
            Идентификатор навигации для отчёта о прослушивании. Если у трека он не задан, используется значение
            очереди. Задаётся, когда трек добавлен в очередь с другого экрана.
        playback_action_id (:obj:`str`, optional):
            Уникальный идентификатор действия воспроизведения. Создаётся, когда один или несколько элементов попадают
            в очередь.
    """

    from_: str = field(default='', metadata=wire(STRING))
    navigation_id: Optional[str] = field(default=None, metadata=wire(STRING))
    playback_action_id: Optional[str] = field(default=None, metadata=wire(STRING))
