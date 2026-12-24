from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WheelFeedbackItem(YandexMusicModel):
    """Класс, представляющий элемент колеса в обратной связи.

    Attributes:
        type (:obj:`str`, optional): Тип элемента.
        id (:obj:`str`, optional): Уникальный идентификатор элемента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    id: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.id)
