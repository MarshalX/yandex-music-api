from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RecapImage, RecapMargin, RecapSize, RecapTextStyle


@model
class RecapBlock(YandexMusicModel):
    """Класс, представляющий блок слайда итогов.

    Note:
        Известные значения поля `type`: `TEXT`, `COUNTER`, `IMAGE`, `IMAGE_GROUP`.

    Attributes:
        type (:obj:`str`, optional): Тип блока.
        text (:obj:`str`, optional): Текст.
        max_lines (:obj:`int`, optional): Наибольшее количество строк.
        text_style (:obj:`yandex_music.RecapTextStyle`, optional): Стиль текста.
        value (:obj:`int`, optional): Значение счётчика.
        image (:obj:`yandex_music.RecapImage`, optional): Изображение.
        images (:obj:`list` из :obj:`yandex_music.RecapImage`, optional): Изображения.
        size (:obj:`yandex_music.RecapSize`, optional): Размер.
        scale_type (:obj:`str`, optional): Тип масштабирования.
        horizontal_alignment (:obj:`str`, optional): Горизонтальное выравнивание.
        margin (:obj:`yandex_music.RecapMargin`, optional): Отступы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    text: Optional[str] = None
    max_lines: Optional[int] = None
    text_style: Optional['RecapTextStyle'] = None
    value: Optional[int] = None
    image: Optional['RecapImage'] = None
    images: Optional[List['RecapImage']] = None
    size: Optional['RecapSize'] = None
    scale_type: Optional[str] = None
    horizontal_alignment: Optional[str] = None
    margin: Optional['RecapMargin'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.text, self.value, self.image)
