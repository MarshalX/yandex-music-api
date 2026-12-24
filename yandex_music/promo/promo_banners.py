from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType, PromoBanner, PromoBannersReporting


@model
class PromoBanners(YandexMusicModel):
    """Класс, представляющий рекламные баннеры альбомов.

    Attributes:
        album_banners (:obj:`list` из :obj:`yandex_music.PromoBanner`, optional): Баннеры.
        reporting (:obj:`yandex_music.PromoBannersReporting`, optional): Учёт показов.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album_banners: Optional[List['PromoBanner']] = None
    reporting: Optional['PromoBannersReporting'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.album_banners, self.reporting)
