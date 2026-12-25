from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonConcertMap, SkeletonMetroStation


@model
class SkeletonConcertPlace(YandexMusicModel):
    """Класс, представляющий блок скелетона с местом концерта.

    Attributes:
        place (:obj:`str`, optional): Название места.
        city (:obj:`str`, optional): Город.
        address (:obj:`str`, optional): Адрес.
        metro_stations (:obj:`list` из :obj:`yandex_music.SkeletonMetroStation`, optional): Станции метро.
        map (:obj:`yandex_music.SkeletonConcertMap`, optional): Карта.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    place: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None
    metro_stations: Optional[List['SkeletonMetroStation']] = None
    map: Optional['SkeletonConcertMap'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.place, self.city, self.address)
