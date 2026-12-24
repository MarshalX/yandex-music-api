from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapFontSize(YandexMusicModel):
    """Класс, представляющий размер шрифта на слайде итогов.

    Note:
        Известные значения поля `type`: `FIXED`, `AUTO`.

    Attributes:
        type (:obj:`str`, optional): Тип размера.
        value (:obj:`float`, optional): Размер.
        min (:obj:`float`, optional): Наименьший размер.
        max (:obj:`float`, optional): Наибольший размер.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    value: Optional[float] = None
    min: Optional[float] = None
    max: Optional[float] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.value, self.min, self.max)
