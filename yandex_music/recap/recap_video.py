from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapVideo(YandexMusicModel):
    """Класс, представляющий управление видео слайда итогов.

    Attributes:
        type (:obj:`str`, optional): Тип действия.
        from_ms (:obj:`int`, optional): Начало отрезка в миллисекундах.
        to_ms (:obj:`int`, optional): Конец отрезка в миллисекундах.
        position_ms (:obj:`int`, optional): Позиция в миллисекундах.
        start_image_url (:obj:`str`, optional): Ссылка на начальное изображение.
        end_image_url (:obj:`str`, optional): Ссылка на конечное изображение.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    from_ms: Optional[int] = None
    to_ms: Optional[int] = None
    position_ms: Optional[int] = None
    start_image_url: Optional[str] = None
    end_image_url: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.from_ms, self.to_ms, self.position_ms)
