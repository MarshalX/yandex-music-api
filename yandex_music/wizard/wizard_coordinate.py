from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WizardCoordinate(YandexMusicModel):
    """Класс, представляющий положение исполнителя в сетке.

    Attributes:
        x (:obj:`int`, optional): Номер столбца.
        y (:obj:`int`, optional): Номер строки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    x: Optional[int] = None
    y: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.x, self.y)
