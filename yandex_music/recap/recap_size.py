from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapSize(YandexMusicModel):
    """Класс, представляющий размер блока слайда итогов.

    Attributes:
        type (:obj:`str`, optional): Тип размера.
        width (:obj:`float`, optional): Ширина.
        height (:obj:`float`, optional): Высота.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    width: Optional[float] = None
    height: Optional[float] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.width, self.height)
