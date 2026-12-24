from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class ChartPosition(YandexMusicModel):
    """Класс, представляющий позицию в чарте.

    Note:
        Известные значения поля `progress`: `same`, `up`, `down`, `new`.

    Attributes:
        position (:obj:`int`, optional): Место в чарте.
        progress (:obj:`str`, optional): Изменение относительно прошлого чарта.
        shift (:obj:`int`, optional): Сдвиг относительно прошлого чарта.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    position: Optional[int] = None
    progress: Optional[str] = None
    shift: Optional[int] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.position, self.progress)
