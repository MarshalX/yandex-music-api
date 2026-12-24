from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PromoImpression(YandexMusicModel):
    """Класс, представляющий учёт показа рекламы.

    Attributes:
        url (:obj:`str`, optional): Ссылка для учёта.
        time_ms (:obj:`int`, optional): Время показа в миллисекундах.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    url: Optional[str] = None
    time_ms: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.url, self.time_ms)
