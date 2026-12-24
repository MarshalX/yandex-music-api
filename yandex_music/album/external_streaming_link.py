from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, ExternalStreamingService


@model
class ExternalStreamingLink(YandexMusicModel):
    """Класс, представляющий ссылку на альбом во внешнем стриминговом сервисе.

    Attributes:
        service (:obj:`yandex_music.ExternalStreamingService`, optional): Стриминговый сервис.
        url (:obj:`str`, optional): Ссылка на альбом.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    service: Optional['ExternalStreamingService'] = None
    url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.service, self.url)
