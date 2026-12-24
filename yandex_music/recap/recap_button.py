from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapButtonData


@model
class RecapButton(YandexMusicModel):
    """Класс, представляющий кнопку слайда итогов.

    Note:
        Известные значения поля `type`: `SHARE`, `SIMPLE`.

    Attributes:
        type (:obj:`str`, optional): Тип кнопки.
        data (:obj:`yandex_music.RecapButtonData`, optional): Данные кнопки.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['RecapButtonData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
