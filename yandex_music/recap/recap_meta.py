from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapMeta(YandexMusicModel):
    """Класс, представляющий метаданные слайда итогов.

    Attributes:
        color (:obj:`str`, optional): Цвет.
        animation_delay (:obj:`float`, optional): Задержка анимации.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    color: Optional[str] = None
    animation_delay: Optional[float] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.color, self.animation_delay)
