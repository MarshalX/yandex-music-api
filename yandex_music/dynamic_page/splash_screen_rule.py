from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SplashScreenRule(YandexMusicModel):
    """Класс, представляющий правило показа заставки.

    Note:
        Известные значения поля ``type``: ``always``, ``daily``, ``timeout``.

    Attributes:
        type (:obj:`str`, optional): Тип правила.
        timeout_ms (:obj:`int`, optional): Интервал между показами в миллисекундах.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    timeout_ms: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.timeout_ms)
