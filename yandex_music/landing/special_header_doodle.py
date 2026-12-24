from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonViewAllAction


@model
class SpecialHeaderDoodle(YandexMusicModel):
    """Класс, представляющий рисунок особой шапки лендинга.

    Attributes:
        action (:obj:`yandex_music.SkeletonViewAllAction`, optional): Действие при нажатии.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    action: Optional['SkeletonViewAllAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.action,)
