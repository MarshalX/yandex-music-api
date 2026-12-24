from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, MainPageAction, MainPageCover, MainPageLabel


@model
class MainPageCommunication(YandexMusicModel):
    """Класс, представляющий коммуникацию на главной странице.

    Attributes:
        cover (:obj:`yandex_music.MainPageCover`, optional): Обложка.
        label (:obj:`yandex_music.MainPageLabel`, optional): Подпись.
        action (:obj:`yandex_music.MainPageAction`, optional): Действие по нажатию.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    cover: Optional['MainPageCover'] = None
    label: Optional['MainPageLabel'] = None
    action: Optional['MainPageAction'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.cover, self.label, self.action)
