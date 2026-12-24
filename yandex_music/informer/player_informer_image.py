from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class PlayerInformerImage(YandexMusicModel):
    """Класс, представляющий изображение информера плеера.

    Attributes:
        url (:obj:`str`, optional): Ссылка на изображение.
        is_tintable (:obj:`bool`, optional): Можно ли перекрашивать изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    url: Optional[str] = None
    is_tintable: Optional[bool] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.url, self.is_tintable)
