from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class ExternalStreamingService(YandexMusicModel):
    """Класс, представляющий внешний стриминговый сервис.

    Attributes:
        name (:obj:`str`, optional): Название сервиса.
        logo_url (:obj:`str`, optional): Ссылка на логотип сервиса.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    name: Optional[str] = None
    logo_url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.name,)
