from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ArtistFamiliarCollection, ArtistFamiliarWave, ClientType


@model
class ArtistFamiliarYou(YandexMusicModel):
    """Класс, представляющий знакомые пользователю материалы артиста.

    Attributes:
        wave (:obj:`yandex_music.ArtistFamiliarWave`, optional): Материалы из волны.
        collection (:obj:`yandex_music.ArtistFamiliarCollection`, optional): Материалы из коллекции.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    wave: Optional['ArtistFamiliarWave'] = None
    collection: Optional['ArtistFamiliarCollection'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.wave, self.collection)
