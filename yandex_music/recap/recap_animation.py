from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapAnimation(YandexMusicModel):
    """Класс, представляющий анимацию слайда итогов.

    Attributes:
        type (:obj:`str`, optional): Тип анимации.
        delay_ms (:obj:`int`, optional): Задержка в миллисекундах.
        duration_ms (:obj:`int`, optional): Длительность в миллисекундах.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    delay_ms: Optional[int] = None
    duration_ms: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.delay_ms, self.duration_ms)
