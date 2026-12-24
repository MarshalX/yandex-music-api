from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, RadioRegion


@model
class RadioRegions(YandexMusicModel):
    """Класс, представляющий список регионов эфирного радио.

    Attributes:
        regions (:obj:`list` из :obj:`yandex_music.RadioRegion`, optional): Регионы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    regions: Optional[List['RadioRegion']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.regions,)
