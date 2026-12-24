from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DivLayout


@model
class SplashScreenData(YandexMusicModel):
    """Класс, представляющий содержимое заставки.

    Attributes:
        div (:obj:`yandex_music.DivLayout`, optional): Разметка заставки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    div: Optional['DivLayout'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.div,)
