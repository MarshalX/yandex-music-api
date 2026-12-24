from typing import TYPE_CHECKING, List, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import (
        Album,
        Artist,
        ClientType,
        Cover,
        PromoBannerReporting,
        PromoImpression,
        PromoPlaybackParams,
    )


@model
class PromoBanner(YandexMusicModel):
    """Класс, представляющий рекламный баннер альбома.

    Attributes:
        album (:obj:`yandex_music.Album`, optional): Альбом.
        artists (:obj:`list` из :obj:`yandex_music.Artist`, optional): Исполнители.
        cover (:obj:`yandex_music.Cover`, optional): Обложка.
        cover_content_mode (:obj:`str`, optional): Способ отображения обложки.
        advertiser_artist_id (:obj:`str`, optional): Уникальный идентификатор исполнителя рекламодателя.
        playback_params (:obj:`yandex_music.PromoPlaybackParams`, optional): Параметры воспроизведения.
        reporting (:obj:`yandex_music.PromoBannerReporting`, optional): Учёт нажатий.
        ad_impressions (:obj:`yandex_music.PromoImpression`, optional): Учёт показа баннера.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album: Optional['Album'] = None
    artists: Optional[List['Artist']] = None
    cover: Optional['Cover'] = None
    cover_content_mode: Optional[str] = None
    advertiser_artist_id: Optional[str] = None
    playback_params: Optional['PromoPlaybackParams'] = None
    reporting: Optional['PromoBannerReporting'] = None
    ad_impressions: Optional['PromoImpression'] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (self.album, self.artists)
