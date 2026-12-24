from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class LandingItemsWebMeta(YandexMusicModel):
    """Класс, представляющий метаданные страницы блока.

    Attributes:
        title (:obj:`str`, optional): Заголовок страницы.
        description (:obj:`str`, optional): Описание страницы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    description: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.description)
