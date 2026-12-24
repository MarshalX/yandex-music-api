from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapImage


@model
class RecapStatsItem(YandexMusicModel):
    """Класс, представляющий строку статистики на слайде итогов.

    Attributes:
        title (:obj:`str`, optional): Заголовок.
        subtitle (:obj:`str`, optional): Подзаголовок.
        image (:obj:`yandex_music.RecapImage`, optional): Изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    title: Optional[str] = None
    subtitle: Optional[str] = None
    image: Optional['RecapImage'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.title, self.subtitle)
