from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class ArtistExtraAction(YandexMusicModel):
    """Класс, представляющий дополнительную кнопку-действие на странице артиста.

    Note:
        Известные значения `type`: `donation` - донат артисту, `default` - ссылка (билеты на концерт, лендинг и т.п.).

    Attributes:
        type (:obj:`str`, optional): Тип действия.
        title (:obj:`str`, optional): Текст кнопки.
        color (:obj:`str`, optional): HEX-цвет кнопки.
        url (:obj:`str`, optional): URL-ссылка.
        view_browser (:obj:`bool`, optional): Открывать ли ссылку во встроенном браузере.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    title: Optional[str] = None
    color: Optional[str] = None
    url: Optional[str] = None
    view_browser: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.title, self.url)
