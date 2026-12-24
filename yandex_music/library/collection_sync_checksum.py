from typing import TYPE_CHECKING, Optional

from yandex_music import YandexMusicModel
from yandex_music.utils import model

if TYPE_CHECKING:
    from yandex_music import ClientType


@model
class CollectionSyncChecksum(YandexMusicModel):
    """Класс, представляющий контрольные суммы раздела коллекции.

    Note:
        Заполнены только суммы своего раздела.

    Attributes:
        album_ids_mur_mur2 (:obj:`str`, optional): Сумма понравившихся альбомов.
        liked_artist_ids_mur_mur2 (:obj:`str`, optional): Сумма понравившихся исполнителей.
        disliked_artist_ids_mur_mur2 (:obj:`str`, optional): Сумма нерекомендуемых исполнителей.
        liked_clip_ids_mur_mur2 (:obj:`str`, optional): Сумма понравившихся клипов.
        disliked_clip_ids_mur_mur2 (:obj:`str`, optional): Сумма нерекомендуемых клипов.
        liked_track_ids_mur_mur2 (:obj:`str`, optional): Сумма понравившихся треков.
        disliked_track_ids_mur_mur2 (:obj:`str`, optional): Сумма нерекомендуемых треков.
        liked_waves_mur_mur2 (:obj:`str`, optional): Сумма понравившихся волн.
        track_ids_mur_mur2 (:obj:`str`, optional): Сумма треков плейлиста.
        client (:obj:`yandex_music.Client`, optional): Клиент Yandex Music.
    """

    album_ids_mur_mur2: Optional[str] = None
    liked_artist_ids_mur_mur2: Optional[str] = None
    disliked_artist_ids_mur_mur2: Optional[str] = None
    liked_clip_ids_mur_mur2: Optional[str] = None
    disliked_clip_ids_mur_mur2: Optional[str] = None
    liked_track_ids_mur_mur2: Optional[str] = None
    disliked_track_ids_mur_mur2: Optional[str] = None
    liked_waves_mur_mur2: Optional[str] = None
    track_ids_mur_mur2: Optional[str] = None
    client: Optional['ClientType'] = None

    def __post_init__(self) -> None:
        self._id_attrs = (
            self.album_ids_mur_mur2,
            self.liked_artist_ids_mur_mur2,
            self.disliked_artist_ids_mur_mur2,
            self.liked_clip_ids_mur_mur2,
            self.disliked_clip_ids_mur_mur2,
            self.liked_track_ids_mur_mur2,
            self.disliked_track_ids_mur_mur2,
            self.liked_waves_mur_mur2,
            self.track_ids_mur_mur2,
        )
