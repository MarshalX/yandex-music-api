from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapText(YandexMusicModel):
    """Класс, представляющий текст коллажа на слайде итогов.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        size (:obj:`str`, optional): Размер.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    subtitle: Optional[str] = None
    size: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.subtitle)
