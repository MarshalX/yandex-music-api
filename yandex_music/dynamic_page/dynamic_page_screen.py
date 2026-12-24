from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, DivLayout


@model
class DynamicPageScreen(YandexMusicModel):
    """Класс, представляющий экран динамической страницы.

    Attributes:
        layout (:obj:`str`, optional): Вид разметки.
        div (:obj:`yandex_music.DivLayout`, optional): Разметка экрана.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    layout: Optional[str] = None
    div: Optional['DivLayout'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.layout, self.div)
