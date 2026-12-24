from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapRectangle(YandexMusicModel):
    """Класс, представляющий положение изображения в коллаже.

    Attributes:
        x (:obj:`float`, optional): Координата X.
        y (:obj:`float`, optional): Координата Y.
        z (:obj:`float`, optional): Координата Z.
        width (:obj:`float`, optional): Ширина.
        height (:obj:`float`, optional): Высота.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    x: Optional[float] = None
    y: Optional[float] = None
    z: Optional[float] = None
    width: Optional[float] = None
    height: Optional[float] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.x, self.y, self.z, self.width, self.height)
