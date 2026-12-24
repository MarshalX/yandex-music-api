from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, WheelContextData


@model
class WheelContext(YandexMusicModel):
    """Класс, представляющий контекст воспроизведения для колеса.

    Note:
        Известные значения поля `type`: `ALBUM`, `ARTIST`, `PLAYLIST`, `WAVE`, `CLIP`, `GENERATIVE`, `EMPTY`, `OTHER`.

    Attributes:
        type (:obj:`str`, optional): Тип контекста.
        data (:obj:`yandex_music.WheelContextData`, optional): Данные контекста.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['WheelContextData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
