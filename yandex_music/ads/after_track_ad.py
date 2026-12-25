from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import Ad, ClientType


@model
class AfterTrackAd(YandexMusicModel):
    """Класс, представляющий ответ на запрос рекламы после трека.

    Attributes:
        ad (:obj:`yandex_music.Ad`, optional): Решение о показе рекламы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    ad: Optional['Ad'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.ad,)
