from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SimilarEntityData


@model
class WaveShare(YandexMusicModel):
    """Класс, представляющий волну, которой поделились по ссылке.

    Attributes:
        data (:obj:`yandex_music.SimilarEntityData`, optional): Волна и её агент.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    data: Optional['SimilarEntityData'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.data,)
