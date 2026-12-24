from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapMargin(YandexMusicModel):
    """Класс, представляющий отступы блока слайда итогов.

    Attributes:
        left (:obj:`float`, optional): Отступ слева.
        right (:obj:`float`, optional): Отступ справа.
        top (:obj:`float`, optional): Отступ сверху.
        bottom (:obj:`float`, optional): Отступ снизу.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    left: Optional[float] = None
    right: Optional[float] = None
    top: Optional[float] = None
    bottom: Optional[float] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.left, self.right, self.top, self.bottom)
