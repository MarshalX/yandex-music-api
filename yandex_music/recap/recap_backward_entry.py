from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapAnimation, RecapVideo


@model
class RecapBackwardEntry(YandexMusicModel):
    """Класс, представляющий возврат к состоянию слайда итогов.

    Attributes:
        type (:obj:`str`, optional): Тип возврата.
        animation (:obj:`yandex_music.RecapAnimation`, optional): Анимация.
        video (:obj:`yandex_music.RecapVideo`, optional): Управление видео.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    animation: Optional['RecapAnimation'] = None
    video: Optional['RecapVideo'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.animation)
