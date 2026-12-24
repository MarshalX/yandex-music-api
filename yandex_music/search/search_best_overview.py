from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class SearchBestOverview(YandexMusicModel):
    """Класс, представляющий текстовую справку по поисковому запросу.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        message (:obj:`str`, optional): Текст справки.
        expandable (:obj:`bool`, optional): Можно ли развернуть текст.
        visible_lines (:obj:`int`, optional): Количество видимых строк в свёрнутом виде.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    message: Optional[str] = None
    expandable: Optional[bool] = None
    visible_lines: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.message, self.expandable, self.visible_lines)
