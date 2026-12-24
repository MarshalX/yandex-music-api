from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SkeletonShowCondition(YandexMusicModel):
    """Класс, представляющий условие показа блока скелетона.

    Attributes:
        condition (:obj:`str`, optional): Условие.
        meta (:obj:`str`, optional): Данные для проверки условия.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    condition: Optional[str] = None
    meta: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.condition, self.meta)
