from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RadioRegion


@model
class RadioUserRegion(YandexMusicModel):
    """Класс, представляющий регион эфирного радио, определённый для пользователя.

    Attributes:
        region (:obj:`yandex_music.RadioRegion`, optional): Регион.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    region: Optional['RadioRegion'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.region,)
