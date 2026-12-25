from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, SkeletonPromotion


@model
class SkeletonPromotions(YandexMusicModel):
    """Класс, представляющий блок скелетона с промо.

    Attributes:
        promotions (:obj:`list` из :obj:`yandex_music.SkeletonPromotion`, optional): Список промо.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    promotions: Optional[List['SkeletonPromotion']] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.promotions,)
