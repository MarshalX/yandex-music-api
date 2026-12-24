from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PromoImpression


@model
class PromoBannersReporting(YandexMusicModel):
    """Класс, представляющий учёт показов блока рекламных баннеров.

    Attributes:
        block_render (:obj:`yandex_music.PromoImpression`, optional): Учёт отрисовки блока.
        block_impression (:obj:`yandex_music.PromoImpression`, optional): Учёт показа блока.
        ad_impressions (:obj:`yandex_music.PromoImpression`, optional): Учёт показа рекламы.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    block_render: Optional['PromoImpression'] = None
    block_impression: Optional['PromoImpression'] = None
    ad_impressions: Optional['PromoImpression'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.block_render, self.block_impression, self.ad_impressions)
