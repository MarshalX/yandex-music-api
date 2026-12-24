from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WheelFeedbackItem


@model
class WheelFeedback(YandexMusicModel):
    """Класс, представляющий обратную связь по колесу.

    Note:
        Известные значения поля `event_type`: `CLICK`, `VIEW`.

    Attributes:
        wheel_id (:obj:`str`, optional): Уникальный идентификатор колеса.
        timestamp (:obj:`int`, optional): Время события в миллисекундах.
        event_type (:obj:`str`, optional): Тип события.
        item (:obj:`yandex_music.WheelFeedbackItem`, optional): Элемент колеса.
        position (:obj:`int`, optional): Позиция элемента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    wheel_id: Optional[str] = None
    timestamp: Optional[int] = None
    event_type: Optional[str] = None
    item: Optional['WheelFeedbackItem'] = None
    position: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.wheel_id, self.timestamp, self.event_type)
