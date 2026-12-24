from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PlayerInformerImage


@model
class PlayerInformerData(YandexMusicModel):
    """Класс, представляющий данные обычного информера плеера.

    Attributes:
        text (:obj:`str`, optional): Текст.
        link_url (:obj:`str`, optional): Ссылка.
        image (:obj:`yandex_music.PlayerInformerImage`, optional): Изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    text: Optional[str] = None
    link_url: Optional[str] = None
    image: Optional['PlayerInformerImage'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.text, self.link_url)
