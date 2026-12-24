from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapFontSize


@model
class RecapTextStyle(YandexMusicModel):
    """Класс, представляющий стиль текста на слайде итогов.

    Attributes:
        font (:obj:`str`, optional): Шрифт.
        font_size (:obj:`yandex_music.RecapFontSize`, optional): Размер шрифта.
        line_height_multiplier (:obj:`float`, optional): Множитель высоты строки.
        text_align (:obj:`str`, optional): Выравнивание текста.
        color (:obj:`str`, optional): Цвет.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    font: Optional[str] = None
    font_size: Optional['RecapFontSize'] = None
    line_height_multiplier: Optional[float] = None
    text_align: Optional[str] = None
    color: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.font, self.font_size, self.color)
