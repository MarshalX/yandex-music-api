from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, Promotion


@model
class PromotionPreview(YandexMusicModel):
    """Класс, представляющий предпросмотр промо.

    Attributes:
        data (:obj:`yandex_music.Promotion`, optional): Промо.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    data: Optional['Promotion'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.data,)
