from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PromoUtm


@model
class PromoPlaybackParams(YandexMusicModel):
    """Класс, представляющий параметры воспроизведения рекламируемого альбома.

    Attributes:
        yclid (:obj:`str`, optional): Уникальный идентификатор рекламного клика.
        utm (:obj:`yandex_music.PromoUtm`, optional): Рекламные метки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    yclid: Optional[str] = None
    utm: Optional['PromoUtm'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.yclid, self.utm)
