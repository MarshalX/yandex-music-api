from dataclasses import dataclass
from typing import Optional

from yandex_music import SessionEvent


@dataclass(frozen=True, eq=False)
class FeedbackDelivery:
    """Класс, представляющий неотправленную обратную связь волны.

    Attributes:
        session_id (:obj:`str`): Идентификатор сессии радио.
        event (:obj:`yandex_music.SessionEvent`): Событие.
        from_ (:obj:`str`): Место запуска.
        batch_id (:obj:`str`, optional): Идентификатор пачки рекомендаций.
    """

    session_id: str
    event: SessionEvent
    from_: str
    batch_id: Optional[str] = None
