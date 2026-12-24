from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WordsCardSource


@model
class WordsBigCard(YandexMusicModel):
    """Класс, представляющий большую карточку со словами.

    Attributes:
        id (:obj:`str`, optional): Уникальный идентификатор большой карточки.
        text (:obj:`str`, optional): Текст.
        actions (:obj:`list` из :obj:`yandex_music.WordsCardSource`, optional): Ссылки карточки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    id: Optional[str] = None
    text: Optional[str] = None
    actions: Optional[List['WordsCardSource']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.id, self.text)
