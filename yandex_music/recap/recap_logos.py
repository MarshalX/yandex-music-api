from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapLogos(YandexMusicModel):
    """Класс, представляющий логотипы итогов.

    Attributes:
        card (:obj:`str`, optional): Ссылка на логотип карточки.
        portrait (:obj:`str`, optional): Ссылка на вертикальный логотип.
        landscape (:obj:`str`, optional): Ссылка на горизонтальный логотип.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    card: Optional[str] = None
    portrait: Optional[str] = None
    landscape: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.card, self.portrait, self.landscape)
