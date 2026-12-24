from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, LandingItemsWebMeta


@model
class LandingItemsWeb(YandexMusicModel):
    """Класс, представляющий данные блока для веб-версии.

    Attributes:
        meta (:obj:`yandex_music.LandingItemsWebMeta`, optional): Метаданные страницы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    meta: Optional['LandingItemsWebMeta'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.meta,)
