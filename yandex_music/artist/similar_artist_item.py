from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SimilarArtistData


@model
class SimilarArtistItem(YandexMusicModel):
    """Класс, представляющий элемент блока похожих артистов.

    Note:
        Известные значения поля ``type``: ``artist_item``.

    Attributes:
        type (:obj:`str`, optional): Тип элемента.
        data (:obj:`yandex_music.SimilarArtistData`, optional): Данные элемента.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    type: Optional[str] = None
    data: Optional['SimilarArtistData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.type, self.data)
