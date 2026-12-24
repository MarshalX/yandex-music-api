from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PromoCardButton(YandexMusicModel):
    """Класс, представляющий кнопку промо карточки.

    Attributes:
        title (:obj:`str`, optional): Текст кнопки.
        cover_url (:obj:`str`, optional): Ссылка на обложку.
        deeplink (:obj:`str`, optional): Ссылка для мобильного приложения.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    cover_url: Optional[str] = None
    deeplink: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.deeplink)
