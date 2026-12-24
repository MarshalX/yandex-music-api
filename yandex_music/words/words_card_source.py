from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WordsActionPayload


@model
class WordsCardSource(YandexMusicModel):
    """Класс, представляющий источник карточки со словами.

    Attributes:
        title (:obj:`str`, optional): Название.
        url (:obj:`str`, optional): Ссылка.
        favicon_url (:obj:`str`, optional): Ссылка на значок сайта.
        view_browser (:obj:`bool`, optional): Открывать ли ссылку в браузере.
        payload (:obj:`yandex_music.WordsActionPayload`, optional): Дополнительное действие.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    url: Optional[str] = None
    favicon_url: Optional[str] = None
    view_browser: Optional[bool] = None
    payload: Optional['WordsActionPayload'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.url)
