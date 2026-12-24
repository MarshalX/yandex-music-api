from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class WordsCardAction(YandexMusicModel):
    """Класс, представляющий действие карточки со словами.

    Attributes:
        title (:obj:`str`, optional): Текст кнопки.
        link (:obj:`str`, optional): Ссылка.
        weblink (:obj:`str`, optional): Ссылка для веб-версии.
        deeplink (:obj:`str`, optional): Ссылка для мобильного приложения.
        view_browser (:obj:`bool`, optional): Открывать ли ссылку в браузере.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    link: Optional[str] = None
    weblink: Optional[str] = None
    deeplink: Optional[str] = None
    view_browser: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.link)
