from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class RecapImage(YandexMusicModel):
    """Класс, представляющий изображение на слайде итогов.

    Note:
        Известные значения поля `type`: `SINGLE`, `WITH_MASK`.

    Attributes:
        type (:obj:`str`, optional): Тип изображения.
        cover (:obj:`str`, optional): Ссылка на обложку.
        cover_mask (:obj:`str`, optional): Ссылка на маску обложки.
        cover_background (:obj:`str`, optional): Ссылка на фон обложки.
        shape (:obj:`str`, optional): Форма.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    cover: Optional[str] = None
    cover_mask: Optional[str] = None
    cover_background: Optional[str] = None
    shape: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.cover)
